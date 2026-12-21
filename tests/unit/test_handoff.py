"""The handoff export (HND-01)."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from tests.conftest import write_screen
from uiwright.apps import AppType
from uiwright.errors import RefusedError
from uiwright.gate import approve
from uiwright.handoff import handoff
from uiwright.init import init_project
from uiwright.project import UiProject

NOW = datetime(2026, 12, 20, 16, 0, tzinfo=UTC)
TEMPLATE = """<main class="p-6 bg-surface">
  <h1 class="text-xl font-semibold text-fg">{{ title }}</h1>
  {{ kit.field("File name", "name", value=name, id="name") }}
  {{ kit.button("Upload", id="upload") }}
</main>
"""
STATES = "title: Upload\nstates:\n  empty:\n    title: Upload a file\n    name: ''\n  full:\n    title: Upload a file\n    name: accounts.csv\n"


@pytest.fixture
def project(started: Path) -> UiProject:
    write_screen(started, "upload", TEMPLATE, STATES)
    write_screen(
        started,
        "done",
        '<main class="p-4">{{ kit.badge("Done") }}</main>',
        "title: Done\nstates:\n  full: {}\n",
    )
    (started / "ui/screens/upload/notes.md").write_text(
        "# Upload\n\nPick the file to load.\n\nIntent: INT-042\n", encoding="utf-8"
    )
    (started / "ui/flows/flows.yaml").write_text(
        "flows:\n  - name: Load\n    steps:\n      - {screen: upload, control: upload, to: done}\n",
        encoding="utf-8",
    )
    return UiProject(started)


def test_handoff_writes_markdown_and_json(project: UiProject) -> None:
    approve(project, "upload", by="Venkat", now=NOW)
    result = handoff(project, "upload")
    assert result.written == ["ui/handoff/upload.md", "ui/handoff/upload.json"]
    doc = json.loads((project.root / "ui/handoff/upload.json").read_text(encoding="utf-8"))
    assert doc["screen"] == "upload"
    assert doc["purpose"] == "Pick the file to load."
    assert doc["intent"] == "INT-042"
    assert doc["approval"]["by"] == "Venkat"
    assert doc["states"] == ["empty", "full"]
    components = {(c["component"], c.get("id")) for c in doc["components"]}
    assert ("button", "upload") in components
    assert ("field", "name") in components
    assert doc["interactions"] == [{"flow": "Load", "control": "upload", "to": "done"}]
    assert "fg" in doc["tokens"]["colors"]
    assert "6" in doc["tokens"]["spacing"]
    assert doc["layout"][0]["tag"] == "main"
    md = (project.root / "ui/handoff/upload.md").read_text(encoding="utf-8")
    for heading in (
        "## Purpose",
        "## Layout",
        "## Components",
        "## Tokens",
        "## States",
        "## Interactions",
        "## Accessibility",
        "## Acceptance checks",
    ):
        assert heading in md


def test_handoff_without_current_approval_is_refused(project: UiProject) -> None:
    with pytest.raises(RefusedError, match="not approved"):
        handoff(project, "upload")
    assert not (project.root / "ui/handoff").exists()


def test_handoff_all_refuses_if_any_screen_is_not_current(project: UiProject) -> None:
    approve(project, "upload", by="Venkat", now=NOW)
    with pytest.raises(RefusedError, match="done"):
        handoff(project, None)
    approve(project, "done", by="Venkat", now=NOW)
    result = handoff(project, None)
    assert len(result.written) == 4


APP_BODY = {
    "desktop": '<main>{{ kit.menu_bar(["File"]) }}{{ kit.data_grid(["A"], [], id="rows") }}</main>',
    "web": '<main><h1 class="text-xl">T</h1>{{ kit.field("Name", "name", id="rows") }}</main>',
    "mobile": '<main>{{ kit.nav_bar("T") }}{{ kit.list([{"title": "A"}], id="rows") }}</main>',
}


@pytest.mark.parametrize(
    ("app_type", "native", "build_key", "acceptance"),
    [
        ("desktop", "QTableView", "qt", "1280 by 800"),
        ("web", "input", "web", "1280, 820 and 390"),
        ("mobile", "List", "swiftui", "44"),
    ],
)
def test_handoff_names_what_to_build_with(
    workdir: Path, app_type: str, native: str, build_key: str, acceptance: str
) -> None:
    init_project(workdir, AppType(app_type), "Sample")
    write_screen(workdir, "home", APP_BODY[app_type], "title: T\nstates:\n  full: {}\n")
    project = UiProject(workdir)
    approve(project, "home", by="Venkat", now=NOW)
    handoff(project, "home")
    doc = json.loads((workdir / "ui/handoff/home.json").read_text(encoding="utf-8"))
    assert doc["app_type"] == app_type
    assert next(s["width"] for s in doc["sizes"]) in (1280, 390)
    rows = next(c for c in doc["components"] if c.get("id") == "rows")
    assert native in rows["build_with"]
    assert build_key in doc["build"]
    assert {"web", "qt", "swiftui"} & set(doc["build"]) == {build_key}
    assert any(acceptance in line for line in doc["acceptance"])
    assert ("color_values" in doc["tokens"]) == (app_type == "mobile")
    md = (workdir / "ui/handoff/home.md").read_text(encoding="utf-8")
    assert "## App type" in md
    assert native in md


def test_handoff_without_an_app_type_is_as_before(project: UiProject) -> None:
    approve(project, "upload", by="Venkat", now=NOW)
    handoff(project, "upload")
    doc = json.loads((project.root / "ui/handoff/upload.json").read_text(encoding="utf-8"))
    assert doc["app_type"] is None
    assert {"web", "qt"} <= set(doc["build"])
    assert "swiftui" not in doc["build"]
    assert all("build_with" not in c for c in doc["components"])
    assert "## App type" not in (project.root / "ui/handoff/upload.md").read_text(encoding="utf-8")
