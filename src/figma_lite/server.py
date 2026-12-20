"""fl serve: the board and its comments API on 127.0.0.1 only (BRD-03, THR-04)."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, ValidationError

from figma_lite.board import board_html
from figma_lite.comments import add_comment, all_comments, reply_comment, resolve_comment
from figma_lite.errors import FlError, RefusedError, UsageError
from figma_lite.project import UiProject

LOOPBACK = "127.0.0.1"
LOCAL_HOSTS = {"127.0.0.1", "localhost"}
MAX_BODY = 16_384


class CommentAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["add", "reply", "resolve"]
    screen: str
    author: str
    text: str | None = None
    id: str | None = None
    state: str | None = None
    target: str | None = None


def _host_ok(headers: dict[str, str]) -> bool:
    host = headers.get("Host", "").rsplit(":", 1)[0].strip("[]").lower()
    return host in LOCAL_HOSTS


def _origin_ok(headers: dict[str, str]) -> bool:
    origin = headers.get("Origin")
    if origin is None:
        return True
    return origin.startswith(("http://127.0.0.1:", "http://localhost:"))


def handle_api(
    project: UiProject, method: str, path: str, headers: dict[str, str], body: bytes
) -> tuple[int, dict[str, Any]]:
    """Pure request handling, so it can be tested without sockets."""
    if not _host_ok(headers) or not _origin_ok(headers):
        return 403, {"error": "fl serve only answers requests from this machine"}
    if path != "/api/comments":
        return 404, {"error": "not found"}
    if method == "GET":
        return 200, {"comments": all_comments(project)}
    if method != "POST":
        return 405, {"error": "use GET or POST"}
    action = _parse_post(headers, body)
    if isinstance(action, tuple):
        return action
    try:
        result = _apply(project, action)
    except UsageError as error:
        return 400, {"error": str(error)}
    except RefusedError as error:
        return 409, {"error": str(error)}
    except FlError as error:
        return 500, {"error": str(error)}
    return 200, result.as_json()


def _parse_post(headers: dict[str, str], body: bytes) -> CommentAction | tuple[int, dict[str, Any]]:
    if len(body) > MAX_BODY:
        return 413, {"error": f"request is over {MAX_BODY} bytes"}
    if headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
        return 415, {"error": "send application/json"}
    try:
        return CommentAction.model_validate(json.loads(body))
    except (json.JSONDecodeError, UnicodeDecodeError, ValidationError) as error:
        return 400, {"error": f"bad request: {error}".splitlines()[0]}


def _apply(project: UiProject, action: CommentAction) -> Any:
    if action.action == "add":
        return add_comment(
            project,
            action.screen,
            action.text or "",
            author=action.author,
            state=action.state,
            target=action.target,
        )
    if not action.id:
        raise UsageError("reply and resolve need the comment id")
    if action.action == "reply":
        return reply_comment(
            project, action.screen, action.id, action.text or "", author=action.author
        )
    return resolve_comment(project, action.screen, action.id, author=action.author)


def make_server(project: UiProject, port: int = 8765) -> ThreadingHTTPServer:
    """A server bound to 127.0.0.1 only. Port 0 picks a free port."""

    class Handler(BaseHTTPRequestHandler):
        server_version = "fl-serve"

        def _send(self, status: int, payload: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(payload)

        def _headers(self) -> dict[str, str]:
            return dict(self.headers.items())

        def do_GET(self) -> None:
            if self.path in ("/", "/index.html"):
                if not _host_ok(self._headers()):
                    self._send(403, b"forbidden", "text/plain")
                    return
                try:
                    page = board_html(project).encode("utf-8")
                except FlError as error:
                    self._send(500, f"fl: {error}".encode(), "text/plain; charset=utf-8")
                    return
                self._send(200, page, "text/html; charset=utf-8")
                return
            self._json(*handle_api(project, "GET", self.path, self._headers(), b""))

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(min(length, MAX_BODY + 1))
            self._json(*handle_api(project, "POST", self.path, self._headers(), body))

        def _json(self, status: int, doc: dict[str, Any]) -> None:
            self._send(status, json.dumps(doc).encode("utf-8"), "application/json")

        def log_message(self, format: str, *args: Any) -> None:
            return

    return ThreadingHTTPServer((LOOPBACK, port), Handler)
