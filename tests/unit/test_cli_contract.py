"""CLI contract: version, usage errors and the exit-code mapping (CLI-01)."""

import json

import pytest
import typer
from typer.testing import CliRunner

from figma_lite import __version__
from figma_lite.cli import app, finish, run_command
from figma_lite.errors import FlError, RefusedError, UsageError
from figma_lite.result import CommandResult, Problem

runner = CliRunner()


def test_version_prints_package_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == f"fl {__version__}"


def test_unknown_command_is_a_usage_error() -> None:
    result = runner.invoke(app, ["no-such-command"])
    assert result.exit_code == 2


@pytest.mark.parametrize(
    ("error", "code"),
    [(UsageError("bad flag"), 2), (RefusedError("would overwrite"), 3)],
)
def test_typed_errors_map_to_their_exit_codes(error: FlError, code: int) -> None:
    def boom() -> CommandResult:
        raise error

    exit_code, text = run_command(boom, as_json=False)
    assert exit_code == code
    assert str(error) in text


def test_unexpected_error_is_4_without_traceback() -> None:
    def boom() -> CommandResult:
        raise ZeroDivisionError("oops")

    exit_code, text = run_command(boom, as_json=False)
    assert exit_code == 4
    assert "Traceback" not in text


def test_problems_found_is_exit_1_and_json_has_them() -> None:
    def found() -> CommandResult:
        return CommandResult(
            command="check",
            summary="1 problem",
            problems=[Problem(file="ui/x.html", line=3, rule="raw-color", message="m", fix="f")],
        )

    exit_code, text = run_command(found, as_json=True)
    assert exit_code == 1
    doc = json.loads(text)
    assert doc["ok"] is False
    assert doc["problems"][0]["rule"] == "raw-color"


def test_json_error_document_has_code() -> None:
    def boom() -> CommandResult:
        raise RefusedError("nope")

    exit_code, text = run_command(boom, as_json=True)
    assert exit_code == 3
    assert json.loads(text) == {"ok": False, "error": "nope", "exit_code": 3}


def test_text_output_lists_written_files_and_problems() -> None:
    result = CommandResult(
        command="build",
        summary="Built 1 screen",
        written=["ui/build/tokens.css"],
        problems=[Problem(file="ui/a.html", line=2, rule="r", message="bad", fix="do x")],
    )
    text = result.as_text()
    assert "wrote ui/build/tokens.css" in text
    assert "ui/a.html:2: [r] bad. Fix: do x" in text
    assert Problem(file="f", rule="r", message="m").as_text() == "f: [r] m."


def test_finish_prints_errors_to_stderr_and_exits(capsys: pytest.CaptureFixture[str]) -> None:
    def boom() -> CommandResult:
        raise RefusedError("nope")

    with pytest.raises(typer.Exit) as exited:
        finish(boom, as_json=False)
    assert exited.value.exit_code == 3
    assert "fl: nope" in capsys.readouterr().err


def test_unexpected_error_in_json_mode_is_4() -> None:
    def boom() -> CommandResult:
        raise KeyError("k")

    exit_code, text = run_command(boom, as_json=True)
    assert exit_code == 4
    assert json.loads(text)["exit_code"] == 4
