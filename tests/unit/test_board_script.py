"""The board's own script, run in Node against a stand-in page (BRD-01, BRD-02, BRD-05)."""

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

from tests.conftest import REPO, write_screen
from tests.unit.test_board import make
from uiwright.board import build_board
from uiwright.comments import add_comment
from uiwright.project import UiProject

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="needs Node to run the board's script")


def run(root: Path, width: int) -> dict[str, Any]:
    assert NODE
    done = subprocess.run(  # noqa: S603 - fixed interpreter and our own script
        [
            NODE,
            str(REPO / "tests/unit/board_dom.js"),
            str(root / "ui/build/board/index.html"),
            str(width),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    drawn: dict[str, Any] = json.loads(done.stdout)
    return drawn


def typed(root: Path) -> UiProject:
    markup = '<main class="p-4"><h1>Hello</h1>{{ kit.button("Next", id="next") }}</main>'
    for app_type in ("mobile", "web", "desktop"):
        write_screen(
            root,
            f"{app_type}-one",
            markup,
            f"title: One\napp_type: {app_type}\nstates:\n  full: {{}}\n",
        )
    (root / "ui/flows/flows.yaml").write_text(
        "flows:\n  - name: Web\n    steps:\n"
        "      - {screen: web-one, control: next, to: web-one}\n",
        encoding="utf-8",
    )
    return UiProject(root)


def test_board_draws_a_screen_that_has_an_open_comment(started: Path) -> None:
    project = make(started)
    add_comment(project, "first", "Bigger title", author="A")
    build_board(project)
    assert "1 open comment" in run(started, 1400)["grid"]["text"]


def test_a_project_with_no_app_type_keeps_its_board(started: Path) -> None:
    build_board(make(started))
    drawn = run(started, 1400)
    assert drawn["grid"]["frames"] == [[1280, 800], [1280, 800]]
    assert drawn["grid"]["headings"] == []
    assert drawn["widthSwitch"] is True
    assert "filtered" not in drawn
    assert drawn["play"][0]["text"].count("End of flow: Second") == 1


def test_screens_are_grouped_by_app_type_and_web_is_drawn_at_three_sizes(started: Path) -> None:
    build_board(typed(started))
    drawn = run(started, 1400)
    assert drawn["grid"]["headings"] == ["Desktop app", "Web app", "Mobile app"]
    assert drawn["grid"]["frames"] == [
        [1280, 800],
        [1280, 800],
        [820, 1100],
        [390, 844],
        [390, 844],
    ]
    assert drawn["widthSwitch"] is False
    assert drawn["filtered"] == [[390, 844]]
    assert drawn["kit"] == 24


def test_everything_fits_across_a_phone(started: Path) -> None:
    build_board(typed(started))
    drawn = run(started, 390)
    room = 390
    assert max(drawn["grid"]["boxes"]) <= room
    for view in drawn["focus"].values():
        assert max(view["boxes"]) <= room
    assert drawn["focus"]["desktop-one"]["full"] == [1280]
    # A flow through a web app plays at the phone size when the window is a phone.
    assert drawn["play"][0]["frames"] == [[390, 844]]


def test_a_group_reads_in_the_order_of_its_flow(started: Path) -> None:
    for name in ("alpha", "omega"):
        write_screen(
            started,
            name,
            '<main class="p-4"><h1>Hello</h1>{{ kit.button("Next", id="next") }}</main>',
            f"title: {name.title()}\napp_type: web\nstates:\n  full: {{}}\n",
        )
    (started / "ui/flows/flows.yaml").write_text(
        "flows:\n  - name: Back to front\n    steps:\n"
        "      - {screen: omega, control: next, to: alpha}\n",
        encoding="utf-8",
    )
    build_board(UiProject(started))
    text = run(started, 1400)["grid"]["text"]
    assert text.index("Omega") < text.index("Alpha")
