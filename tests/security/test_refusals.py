"""A refusal (exit 3) leaves ui/ byte-for-byte unchanged (CLI-01)."""

import hashlib
from pathlib import Path

from typer.testing import CliRunner

from figma_lite.cli import app
from tests.conftest import write_screen

runner = CliRunner()


def _snapshot(root: Path) -> dict[str, str]:
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted((root / "ui").rglob("*"))
        if p.is_file()
    }


def test_init_over_an_existing_ui_changes_nothing(started: Path) -> None:
    before = _snapshot(started)
    assert runner.invoke(app, ["init", "--root", str(started)]).exit_code == 3
    assert _snapshot(started) == before


def test_handoff_without_approval_changes_nothing(started: Path) -> None:
    write_screen(started, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  full: {}\n")
    before = _snapshot(started)
    assert runner.invoke(app, ["handoff", "--root", str(started)]).exit_code == 3
    assert _snapshot(started) == before


def test_approve_with_problems_changes_nothing(started: Path) -> None:
    write_screen(
        started, "home", '<main style="color: #f00">x</main>', "title: H\nstates:\n  full: {}\n"
    )
    before = _snapshot(started)
    result = runner.invoke(app, ["approve", "home", "--by", "Priya", "--root", str(started)])
    assert result.exit_code == 3
    assert _snapshot(started) == before
