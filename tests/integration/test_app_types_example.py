"""The example that draws one flow as a desktop, a web and a mobile app (DEMO-02, AC-06)."""

import shutil
from pathlib import Path

from tests.conftest import REPO
from uiwright.apps import AppType, screen_app
from uiwright.board import board_data
from uiwright.build import build_all
from uiwright.flows import load_flows
from uiwright.init import init_project
from uiwright.lint import check_project
from uiwright.project import UiProject

EXAMPLE = REPO / "examples/import-app-types/ui"


def example(root: Path) -> UiProject:
    init_project(root, AppType.WEB, "DataLoader++")
    shutil.copytree(EXAMPLE, root / "ui", dirs_exist_ok=True)
    return UiProject(root)


def test_the_same_two_screens_are_drawn_for_each_app_type(workdir: Path) -> None:
    project = example(workdir)
    drawn = {(screen_app(project, s), s.split("-", 1)[1]) for s in project.screen_ids()}
    assert drawn == {(t, name) for t in AppType for name in ("map-fields", "load-results")}


def test_the_example_passes_check_and_builds(workdir: Path) -> None:
    project = example(workdir)
    assert check_project(project).problems == []
    build_all(project)
    pages = list((workdir / "ui/build/screens").glob("*/*.html"))
    assert len(pages) == sum(len(s["states"]) for s in board_data(project)["screens"])


def test_there_is_one_flow_for_each_app_type(workdir: Path) -> None:
    project = example(workdir)
    first = [screen_app(project, flow.steps[0].screen) for flow in load_flows(project).flows]
    assert sorted(first, key=str) == sorted(AppType, key=str)
