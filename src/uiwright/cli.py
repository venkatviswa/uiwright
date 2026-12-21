"""The ``uiw`` command. Thin: parse flags, call one core function, print, exit."""

import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Annotated

import typer

from uiwright import __version__
from uiwright.apps import AppType
from uiwright.errors import UiwError
from uiwright.project import UiProject
from uiwright.result import CommandResult

app = typer.Typer(
    name="uiw",
    help="UIwright: screens as code, from ask to handoff. Works offline.",
    no_args_is_help=True,
    add_completion=False,
    pretty_exceptions_enable=False,
)

RootOpt = Annotated[str, typer.Option("--root", help="Project folder that holds ui/.")]
JsonOpt = Annotated[bool, typer.Option("--json", help="Print one JSON document.")]


def run_command(fn: Callable[[], CommandResult], *, as_json: bool) -> tuple[int, str]:
    """Run a core function and map its outcome to (exit code, output text)."""
    try:
        result = fn()
    except UiwError as error:
        code = error.exit_code
        if as_json:
            return code, json.dumps({"ok": False, "error": str(error), "exit_code": code})
        return code, f"uiw: {error}"
    except Exception as error:  # noqa: BLE001 - the one place unexpected errors become exit 4
        message = f"internal error ({type(error).__name__}): {error}"
        if as_json:
            return 4, json.dumps({"ok": False, "error": message, "exit_code": 4})
        return 4, f"uiw: {message}. Run with --json for details."
    code = 0 if result.ok else 1
    text = json.dumps(result.as_json(), indent=2) if as_json else result.as_text()
    return code, text


def finish(fn: Callable[[], CommandResult], as_json: bool) -> None:
    """Run, print to the right stream, exit with the mapped code."""
    code, text = run_command(fn, as_json=as_json)
    stream = sys.stderr if code >= 2 and not as_json else sys.stdout
    print(text, file=stream)
    raise typer.Exit(code)


def _version(value: bool) -> None:
    if value:
        print(f"uiw {__version__}")
        raise typer.Exit(0)


@app.callback()
def _main(
    version: Annotated[
        bool,
        typer.Option("--version", callback=_version, is_eager=True, help="Print the version."),
    ] = False,
) -> None:
    """UIwright: screens as code, from ask to handoff. Works offline."""


def _project(root: str) -> UiProject:
    return UiProject(Path(root).resolve())


@app.command("init")
def init_cmd(
    root: RootOpt = ".",
    app_type: Annotated[
        AppType | None, typer.Option("--app", help="What kind of app the screens are for.")
    ] = None,
    name: Annotated[str, typer.Option("--name", help="The app's name, for its frame.")] = "",
    as_json: JsonOpt = False,
) -> None:
    """Write the starter ui/ folder: tokens, themes, kit, flows. Refuses to overwrite."""
    from uiwright.init import init_project

    finish(lambda: init_project(Path(root).resolve(), app_type, name), as_json)


@app.command("build")
def build_cmd(root: RootOpt = ".", as_json: JsonOpt = False) -> None:
    """Build token outputs (CSS variables, utilities, Tailwind theme, QSS) into ui/build/."""
    from uiwright.build import build_all

    finish(lambda: build_all(_project(root)), as_json)


@app.command("check")
def check_cmd(
    root: RootOpt = ".",
    screen: Annotated[str | None, typer.Option("--screen", help="Check one screen only.")] = None,
    as_json: JsonOpt = False,
) -> None:
    """Check screens against the kit, tokens, contrast (every theme) and flows. Exit 1 on problems."""
    from uiwright.lint import check_project

    finish(lambda: check_project(_project(root), screen), as_json)


@app.command("board")
def board_cmd(root: RootOpt = ".", as_json: JsonOpt = False) -> None:
    """Write the review board: one self-contained file at ui/build/board/index.html."""
    from uiwright.board import build_board

    finish(lambda: build_board(_project(root)), as_json)


@app.command("serve")
def serve_cmd(
    root: RootOpt = ".",
    port: Annotated[int, typer.Option("--port", help="Port on 127.0.0.1.")] = 8765,
) -> None:
    """Serve the board on 127.0.0.1 so reviewers can add, reply to and resolve comments."""
    from uiwright.server import make_server

    project = _project(root)
    code, text = run_command(lambda: _ready(project), as_json=False)
    if code != 0:
        print(text, file=sys.stderr)
        raise typer.Exit(code)
    try:
        server = make_server(project, port)
    except OSError as error:
        print(f"uiw: cannot listen on 127.0.0.1:{port}: {error}", file=sys.stderr)
        raise typer.Exit(4) from error
    print(
        f"Board at http://127.0.0.1:{server.server_address[1]}/ (this machine only). Ctrl+C stops."
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        server.server_close()


def _ready(project: UiProject) -> CommandResult:
    project.require_ui()
    return CommandResult(command="serve", summary="ready")


@app.command("approve")
def approve_cmd(
    screen: str,
    by: Annotated[str, typer.Option("--by", help="Who approves.")],
    note: Annotated[str | None, typer.Option("--note", help="Why, in a line.")] = None,
    root: RootOpt = ".",
    as_json: JsonOpt = False,
) -> None:
    """Record the UI-approved gate for a screen. Refuses with check problems or open comments."""
    from uiwright.gate import approve

    finish(lambda: approve(_project(root), screen, by=by, note=note), as_json)


@app.command("status")
def status_cmd(root: RootOpt = ".", as_json: JsonOpt = False) -> None:
    """Each screen's states, check problems, open comments and approval."""
    from uiwright.gate import status

    finish(lambda: status(_project(root)), as_json)


@app.command("handoff")
def handoff_cmd(
    screen: Annotated[str | None, typer.Argument(help="One screen, or all.")] = None,
    root: RootOpt = ".",
    as_json: JsonOpt = False,
) -> None:
    """Write ui/handoff/<id>.md and .json. Refuses unless the approval is current."""
    from uiwright.handoff import handoff

    finish(lambda: handoff(_project(root), screen), as_json)


@app.command("screenshot")
def screenshot_cmd(
    screen: Annotated[str | None, typer.Argument(help="One screen, or all.")] = None,
    width: Annotated[
        str, typer.Option("--width", help="desktop or phone, for screens with no app type")
    ] = "desktop",
    root: RootOpt = ".",
    as_json: JsonOpt = False,
) -> None:
    """Save PNGs of each state and theme (needs the optional screenshots extra)."""
    from uiwright.screenshot import WIDTHS, take_screenshots

    if width not in WIDTHS:
        raise typer.BadParameter("use desktop or phone", param_hint="--width")
    finish(lambda: take_screenshots(_project(root), screen, width), as_json)


comment_app = typer.Typer(help="Review comments on screens.", no_args_is_help=True)
app.add_typer(comment_app, name="comment")
AuthorOpt = Annotated[str, typer.Option("--author", help="Who is writing.")]


@comment_app.command("add")
def comment_add(
    screen: str,
    text: str,
    author: AuthorOpt = "reviewer",
    state: Annotated[str | None, typer.Option("--state", help="Which state it is about.")] = None,
    target: Annotated[str | None, typer.Option("--target", help="A control's data-uiw-id.")] = None,
    root: RootOpt = ".",
    as_json: JsonOpt = False,
) -> None:
    """Add a comment on a screen."""
    from uiwright.comments import add_comment

    finish(
        lambda: add_comment(
            _project(root), screen, text, author=author, state=state, target=target
        ),
        as_json,
    )


@comment_app.command("list")
def comment_list(
    screen: Annotated[str | None, typer.Argument(help="One screen, or all.")] = None,
    status: Annotated[str | None, typer.Option("--status", help="open or resolved")] = None,
    root: RootOpt = ".",
    as_json: JsonOpt = False,
) -> None:
    """List comments."""
    from uiwright.comments import list_comments

    finish(lambda: list_comments(_project(root), screen, status), as_json)


@comment_app.command("reply")
def comment_reply(
    screen: str,
    comment_id: str,
    text: str,
    author: AuthorOpt = "reviewer",
    root: RootOpt = ".",
    as_json: JsonOpt = False,
) -> None:
    """Reply to a comment."""
    from uiwright.comments import reply_comment

    finish(lambda: reply_comment(_project(root), screen, comment_id, text, author=author), as_json)


@comment_app.command("resolve")
def comment_resolve(
    screen: str,
    comment_id: str,
    author: AuthorOpt = "reviewer",
    root: RootOpt = ".",
    as_json: JsonOpt = False,
) -> None:
    """Mark a comment resolved."""
    from uiwright.comments import resolve_comment

    finish(lambda: resolve_comment(_project(root), screen, comment_id, author=author), as_json)


def main() -> None:
    """Entry point for the ``uiw`` script."""
    app()
