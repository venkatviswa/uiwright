"""The ``fl`` command. Thin: parse flags, call one core function, print, exit."""

import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Annotated

import typer

from figma_lite import __version__
from figma_lite.errors import FlError
from figma_lite.project import UiProject
from figma_lite.result import CommandResult

app = typer.Typer(
    name="fl",
    help="Figma Lite: screens as code, from ask to handoff. Works offline.",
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
    except FlError as error:
        code = error.exit_code
        if as_json:
            return code, json.dumps({"ok": False, "error": str(error), "exit_code": code})
        return code, f"fl: {error}"
    except Exception as error:  # noqa: BLE001 - the one place unexpected errors become exit 4
        message = f"internal error ({type(error).__name__}): {error}"
        if as_json:
            return 4, json.dumps({"ok": False, "error": message, "exit_code": 4})
        return 4, f"fl: {message}. Run with --json for details."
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
        print(f"fl {__version__}")
        raise typer.Exit(0)


@app.callback()
def _main(
    version: Annotated[
        bool,
        typer.Option("--version", callback=_version, is_eager=True, help="Print the version."),
    ] = False,
) -> None:
    """Figma Lite: screens as code, from ask to handoff. Works offline."""


def _project(root: str) -> UiProject:
    return UiProject(Path(root).resolve())


@app.command("init")
def init_cmd(root: RootOpt = ".", as_json: JsonOpt = False) -> None:
    """Write the starter ui/ folder: tokens, themes, kit, flows. Refuses to overwrite."""
    from figma_lite.init import init_project

    finish(lambda: init_project(Path(root).resolve()), as_json)


@app.command("build")
def build_cmd(root: RootOpt = ".", as_json: JsonOpt = False) -> None:
    """Build token outputs (CSS variables, utilities, Tailwind theme, QSS) into ui/build/."""
    from figma_lite.build import build_all

    finish(lambda: build_all(_project(root)), as_json)


@app.command("check")
def check_cmd(
    root: RootOpt = ".",
    screen: Annotated[str | None, typer.Option("--screen", help="Check one screen only.")] = None,
    as_json: JsonOpt = False,
) -> None:
    """Check screens against the kit, tokens, contrast (every theme) and flows. Exit 1 on problems."""
    from figma_lite.lint import check_project

    finish(lambda: check_project(_project(root), screen), as_json)


def main() -> None:
    """Entry point for the ``fl`` script."""
    app()
