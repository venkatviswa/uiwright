"""uiw init and uiw build through the real command line."""

import json
from pathlib import Path

from typer.testing import CliRunner

from uiwright.cli import app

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
    assert "uiw init" in result.output


def test_check_exits_1_with_problems_and_0_when_clean(started: Path) -> None:
    from tests.conftest import write_screen

    states = "title: T\nstates:\n  full: {}\n"
    write_screen(started, "home", '<main>\n<p style="x">a</p>\n</main>\n', states)
    bad = runner.invoke(app, ["check", "--root", str(started)])
    assert bad.exit_code == 1
    assert "ui/screens/home/screen.html:2: [inline-style]" in bad.output
    write_screen(started, "home", '<main class="p-4">\n<p class="text-fg">a</p>\n</main>\n', states)
    good = runner.invoke(app, ["check", "--root", str(started), "--screen", "home", "--json"])
    assert good.exit_code == 0
    assert json.loads(good.output)["problems"] == []


def test_comment_commands_and_board(started: Path) -> None:
    from tests.conftest import write_screen

    write_screen(started, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  full: {}\n")
    root = ["--root", str(started)]
    added = runner.invoke(app, ["comment", "add", "home", "Too plain", "--author", "Priya", *root])
    assert added.exit_code == 0, added.output
    assert (
        runner.invoke(app, ["comment", "reply", "home", "c1", "Added a card", *root]).exit_code == 0
    )
    listed = runner.invoke(app, ["comment", "list", *root])
    assert "home c1 [open] Priya: Too plain (1 replies)" in listed.output
    assert runner.invoke(app, ["comment", "resolve", "home", "c1", *root]).exit_code == 0
    assert runner.invoke(app, ["comment", "resolve", "home", "c1", *root]).exit_code == 3
    board = runner.invoke(app, ["board", *root])
    assert board.exit_code == 0
    assert (started / "ui/build/board/index.html").is_file()


def test_serve_refuses_without_ui(workdir: Path) -> None:
    result = runner.invoke(app, ["serve", "--root", str(workdir)])
    assert result.exit_code == 3


def test_approve_status_handoff_and_screenshot_commands(started: Path) -> None:
    from tests.conftest import write_screen

    write_screen(started, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  full: {}\n")
    root = ["--root", str(started)]
    early = runner.invoke(app, ["handoff", "home", *root])
    assert early.exit_code == 3
    assert "not approved" in early.output
    approved = runner.invoke(app, ["approve", "home", "--by", "Priya", *root])
    assert approved.exit_code == 0, approved.output
    status = runner.invoke(app, ["status", "--json", *root])
    assert status.exit_code == 0
    assert "current" in status.output
    done = runner.invoke(app, ["handoff", *root])
    assert done.exit_code == 0, done.output
    assert (started / "ui/handoff/home.md").is_file()
    assert runner.invoke(app, ["screenshot", "--width", "tablet", *root]).exit_code == 2
