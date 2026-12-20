"""Comments per screen (BRD-03)."""

from datetime import UTC, datetime
from pathlib import Path

import pytest

from figma_lite.comments import (
    add_comment,
    list_comments,
    load_comments,
    open_count,
    reply_comment,
    resolve_comment,
)
from figma_lite.errors import RefusedError, UsageError
from figma_lite.project import UiProject
from tests.conftest import write_screen

NOW = datetime(2026, 12, 20, 15, 30, tzinfo=UTC)
STATES = "title: Home\nstates:\n  empty: {}\n  full: {}\n"


@pytest.fixture
def project(started: Path) -> UiProject:
    write_screen(
        started, "home", '<main class="p-4">{{ kit.button("Go", id="go") }}</main>', STATES
    )
    return UiProject(started)


def test_add_writes_the_screen_file(project: UiProject) -> None:
    result = add_comment(
        project,
        "home",
        "Make Go say Start load",
        author="Priya",
        state="empty",
        target="go",
        now=NOW,
    )
    assert result.written == ["ui/comments/home.yaml"]
    saved = load_comments(project, "home").comments[0]
    assert saved.id == "c1"
    assert saved.status == "open"
    assert saved.state == "empty"
    assert saved.target == "go"
    assert saved.at == "2026-12-20T15:30:00Z"
    assert open_count(project, "home") == 1


def test_ids_count_up_and_list_filters(project: UiProject) -> None:
    add_comment(project, "home", "one", author="A", now=NOW)
    add_comment(project, "home", "two", author="B", now=NOW)
    resolve_comment(project, "home", "c1", author="A", now=NOW)
    listed = list_comments(project, status="open")
    assert [c["id"] for c in listed.data["comments"]] == ["c2"]
    assert "1 open" in listed.summary


def test_reply_and_resolve(project: UiProject) -> None:
    add_comment(project, "home", "Is this the right label?", author="Priya", now=NOW)
    reply_comment(project, "home", "c1", "Changed to Start load", author="Claude", now=NOW)
    resolve_comment(project, "home", "c1", author="Priya", now=NOW)
    saved = load_comments(project, "home").comments[0]
    assert saved.replies[0].author == "Claude"
    assert saved.status == "resolved"
    assert saved.resolved_by == "Priya"
    assert open_count(project, "home") == 0


def test_resolving_twice_is_refused(project: UiProject) -> None:
    add_comment(project, "home", "x", author="A", now=NOW)
    resolve_comment(project, "home", "c1", author="A", now=NOW)
    with pytest.raises(RefusedError, match="already resolved"):
        resolve_comment(project, "home", "c1", author="A", now=NOW)


def test_unknown_screen_comment_and_state_are_refused(project: UiProject) -> None:
    with pytest.raises(RefusedError, match="no screen named 'nope'"):
        add_comment(project, "nope", "x", author="A", now=NOW)
    with pytest.raises(RefusedError, match="c9"):
        reply_comment(project, "home", "c9", "x", author="A", now=NOW)
    with pytest.raises(RefusedError, match="no state 'loading'"):
        add_comment(project, "home", "x", author="A", state="loading", now=NOW)


@pytest.mark.parametrize("text", ["", "   ", "x" * 2001])
def test_empty_or_huge_text_is_a_usage_error(project: UiProject, text: str) -> None:
    with pytest.raises(UsageError):
        add_comment(project, "home", text, author="A", now=NOW)
