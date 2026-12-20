"""The handoff export (HND-01)."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from figma_lite.errors import RefusedError
from figma_lite.gate import approve
from figma_lite.handoff import handoff
from figma_lite.project import UiProject
from tests.conftest import write_screen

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
