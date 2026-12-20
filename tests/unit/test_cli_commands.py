"""fl init and fl build through the real command line."""

import json
from pathlib import Path

from typer.testing import CliRunner

from figma_lite.cli import app

runner = CliRunner()


def test_init_then_build_writes_outputs(workdir: Path) -> None:
    first = runner.invoke(app, ["init", "--root", str(workdir)])
    assert first.exit_code == 0, first.output
    second = runner.invoke(app, ["build", "--root", str(workdir), "--json"])
    assert second.exit_code == 0, second.output
    doc = json.loads(second.output)
    assert doc["ok"] is True
    assert "ui/build/tokens.css" in doc["written"]


def test_init_twice_is_refused_with_exit_3(workdir: Path) -> None:
    runner.invoke(app, ["init", "--root", str(workdir)])
    again = runner.invoke(app, ["init", "--root", str(workdir)])
    assert again.exit_code == 3
    assert "nothing written" in again.output


def test_build_without_ui_is_refused(workdir: Path) -> None:
    result = runner.invoke(app, ["build", "--root", str(workdir)])
    assert result.exit_code == 3
    assert "fl init" in result.output
