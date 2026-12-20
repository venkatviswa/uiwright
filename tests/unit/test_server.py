"""fl serve: loopback only, comments API (BRD-03, THR-04)."""

import http.client
import json
import threading
from pathlib import Path

import pytest

from figma_lite.comments import load_comments
from figma_lite.project import UiProject
from figma_lite.server import handle_api, make_server
from tests.conftest import write_screen

HOST = {"Host": "127.0.0.1:8765", "Content-Type": "application/json"}


@pytest.fixture
def project(started: Path) -> UiProject:
    write_screen(
        started, "home", '<main class="p-4">x</main>', "title: Home\nstates:\n  full: {}\n"
    )
    return UiProject(started)


def post(
    project: UiProject, payload: object, headers: dict[str, str] | None = None
) -> tuple[int, dict[str, object]]:
    body = json.dumps(payload).encode()
    return handle_api(project, "POST", "/api/comments", headers or HOST, body)


def test_add_reply_resolve_through_the_api(project: UiProject) -> None:
    status, doc = post(
        project, {"action": "add", "screen": "home", "text": "Hi", "author": "Priya"}
    )
    assert status == 200, doc
    assert (
        post(
            project,
            {"action": "reply", "screen": "home", "id": "c1", "text": "Ok", "author": "Claude"},
        )[0]
        == 200
    )
    assert (
        post(project, {"action": "resolve", "screen": "home", "id": "c1", "author": "Priya"})[0]
        == 200
    )
    assert load_comments(project, "home").comments[0].status == "resolved"
    status, doc = handle_api(project, "GET", "/api/comments", HOST, b"")
    assert status == 200
    assert doc["comments"]["home"][0]["replies"][0]["text"] == "Ok"  # type: ignore[index]


@pytest.mark.parametrize(
    ("headers", "expected"),
    [
        ({"Host": "evil.example:8765", "Content-Type": "application/json"}, 403),
        ({**HOST, "Origin": "https://evil.example"}, 403),
        ({"Host": "127.0.0.1:8765", "Content-Type": "text/plain"}, 415),
    ],
)
def test_foreign_requests_are_refused(
    project: UiProject, headers: dict[str, str], expected: int
) -> None:
    status, _ = post(
        project, {"action": "add", "screen": "home", "text": "x", "author": "A"}, headers
    )
    assert status == expected


def test_bad_payloads_are_refused(project: UiProject) -> None:
    assert handle_api(project, "POST", "/api/comments", HOST, b"{nope")[0] == 400
    assert post(project, {"action": "delete", "screen": "home"})[0] == 400
    assert post(project, {"action": "add", "screen": "nope", "text": "x", "author": "A"})[0] == 409
    assert handle_api(project, "POST", "/api/comments", HOST, b"x" * 20_000)[0] == 413
    assert handle_api(project, "GET", "/etc/passwd", HOST, b"")[0] == 404


def test_server_binds_loopback_and_serves_the_board(project: UiProject) -> None:
    server = make_server(project, port=0)
    assert server.server_address[0] == "127.0.0.1"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request("GET", "/")
        response = conn.getresponse()
        page = response.read().decode()
        assert response.status == 200
        assert 'id="fl-data"' in page
        conn.request(
            "POST",
            "/api/comments",
            body=json.dumps({"action": "add", "screen": "home", "text": "Live", "author": "A"}),
            headers={"Content-Type": "application/json"},
        )
        assert conn.getresponse().status == 200
    finally:
        server.shutdown()
        server.server_close()
