"""Hostile input stays data (THR-02, THR-03)."""

from pathlib import Path

import pytest

from figma_lite.board import build_board
from figma_lite.comments import add_comment
from figma_lite.errors import RefusedError
from figma_lite.lint import check_project
from figma_lite.project import UiProject
from figma_lite.render import load_states
from tests.conftest import write_screen


def test_yaml_python_tags_are_refused(started: Path) -> None:
    write_screen(
        started, "home", "<main>x</main>", "title: !!python/object/apply:os.system ['true']\n"
    )
    with pytest.raises(RefusedError):
        load_states(UiProject(started), "home")


def test_templates_cannot_reach_python_internals(started: Path) -> None:
    write_screen(
        started,
        "home",
        "<main>{{ ''.__class__.__mro__ }}</main>",
        "title: H\nstates:\n  full: {}\n",
    )
    result = check_project(UiProject(started))
    assert any(p.rule == "render" for p in result.problems)


def test_state_text_is_escaped_in_rendered_pages(started: Path) -> None:
    write_screen(
        started,
        "home",
        '<main class="p-4">{{ name }}</main>',
        "title: H\nstates:\n  full:\n    name: '<img src=x onerror=alert(1)>'\n",
    )
    build_board(UiProject(started))
    board = (started / "ui/build/board/index.html").read_text("utf-8")
    assert "<img src=x onerror" not in board


def test_comment_text_cannot_close_the_data_block(started: Path) -> None:
    write_screen(started, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  full: {}\n")
    add_comment(UiProject(started), "home", "</script><script>alert(1)</script>", author="x")
    build_board(UiProject(started))
    board = (started / "ui/build/board/index.html").read_text("utf-8")
    assert "</script><script>alert(1)" not in board
