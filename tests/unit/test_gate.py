"""The UI-approved gate (GATE-01, AC-04)."""

from datetime import UTC, datetime
from pathlib import Path

import pytest

from figma_lite.comments import add_comment, resolve_comment
from figma_lite.errors import RefusedError
from figma_lite.gate import approval_states, approve, require_current
from figma_lite.project import UiProject
from tests.conftest import write_screen

NOW = datetime(2026, 12, 20, 16, 0, tzinfo=UTC)
CLEAN = '<main class="p-4">\n{{ kit.button("Go", id="go") }}\n</main>\n'
STATES = "title: Home\nstates:\n  full: {}\n"


@pytest.fixture
def project(started: Path) -> UiProject:
    write_screen(started, "home", CLEAN, STATES)
    return UiProject(started)


def test_approve_records_a_current_approval(project: UiProject) -> None:
    result = approve(project, "home", by="Venkat", now=NOW)
    assert result.written == ["ui/approvals.yaml"]
    state = approval_states(project)["home"]
    assert state["status"] == "current"
    assert state["by"] == "Venkat"
    assert state["at"] == "2026-12-20T16:00:00Z"
    require_current(project, "home")


def test_approve_is_refused_while_check_finds_problems(project: UiProject) -> None:
    write_screen(project.root, "home", '<main>\n<p style="x">a</p>\n</main>\n', STATES)
    with pytest.raises(RefusedError, match="fl check"):
        approve(project, "home", by="Venkat", now=NOW)
    assert not project.approvals_file.exists()


def test_approve_is_refused_with_open_comments(project: UiProject) -> None:
    add_comment(project, "home", "Rename Go", author="Priya", now=NOW)
    with pytest.raises(RefusedError, match="1 open comment"):
        approve(project, "home", by="Venkat", now=NOW)
    resolve_comment(project, "home", "c1", author="Priya", now=NOW)
    approve(project, "home", by="Venkat", now=NOW)


@pytest.mark.parametrize(
    "change",
    [
        "ui/tokens/themes/light.json",
        "ui/kit/button.html",
        "ui/screens/home/states.yaml",
        "ui/flows/flows.yaml",
    ],
)
def test_any_source_change_makes_the_approval_stale(project: UiProject, change: str) -> None:
    approve(project, "home", by="Venkat", now=NOW)
    path = project.root / change
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert approval_states(project)["home"]["status"] == "stale"
    with pytest.raises(RefusedError, match="stale"):
        require_current(project, "home")


def test_unapproved_screen_has_no_approval(project: UiProject) -> None:
    assert approval_states(project)["home"]["status"] == "none"
    with pytest.raises(RefusedError, match="not approved"):
        require_current(project, "home")
