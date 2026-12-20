"""Screens render in every state (SCR-01, SCR-02)."""

import json
from pathlib import Path

import pytest

from figma_lite.build import build_all
from figma_lite.errors import RefusedError
from figma_lite.project import UiProject
from figma_lite.render import render_screen
from tests.conftest import write_screen

TEMPLATE = """<main class="p-4 bg-surface">
  <h1 class="text-lg font-semibold text-fg">{{ title }}</h1>
  {% if rows %}{{ kit.table(["File", "Rows"], rows) }}
  {% else %}{{ kit.empty_state("Nothing here", action={"label": "Upload"}) }}{% endif %}
</main>
"""

STATES = """title: Files
states:
  empty:
    title: Files
    rows: []
  full:
    title: Files
    rows:
      - {File: accounts.csv, Rows: 1200}
"""


def test_screen_renders_each_state_standalone(started: Path) -> None:
    write_screen(started, "files", TEMPLATE, STATES)
    project = UiProject(started)
    empty = render_screen(project, "files", "empty")
    full = render_screen(project, "files", "full")
    assert empty.startswith("<!doctype html>")
    assert 'data-theme="light"' in empty
    assert 'data-fl-screen="files"' in empty
    assert 'data-fl-component="empty_state"' in empty
    assert "accounts.csv" in full
    assert "<link" not in full
    assert "<script" not in full


def test_only_used_utilities_are_inlined(started: Path) -> None:
    write_screen(started, "files", TEMPLATE, STATES)
    html = render_screen(UiProject(started), "files", "full")
    assert ".p-4 {" in html
    assert ".p-8 {" not in html
    assert "--fl-surface:" in html


def test_unknown_state_is_refused(started: Path) -> None:
    write_screen(started, "files", TEMPLATE, STATES)
    with pytest.raises(RefusedError, match="loading"):
        render_screen(UiProject(started), "files", "loading")


def test_undefined_variable_is_refused_with_file_and_line(started: Path) -> None:
    write_screen(started, "files", "<p>ok</p>\n<p>{{ missing }}</p>\n", STATES)
    with pytest.raises(RefusedError, match=r"ui/screens/files/screen\.html:2"):
        render_screen(UiProject(started), "files", "full")


def test_template_syntax_error_is_refused(started: Path) -> None:
    write_screen(started, "files", "<p>{% if %}</p>\n", STATES)
    with pytest.raises(RefusedError, match=r"screen\.html:1"):
        render_screen(UiProject(started), "files", "full")


def test_sandbox_blocks_python_internals(started: Path) -> None:
    write_screen(started, "files", "{{ ''.__class__.__mro__ }}", STATES)
    with pytest.raises(RefusedError, match="not allowed"):
        render_screen(UiProject(started), "files", "full")


def test_states_file_is_validated(started: Path) -> None:
    write_screen(started, "files", TEMPLATE, "title: Files\nstates: nope\n")
    with pytest.raises(RefusedError, match=r"states\.yaml"):
        render_screen(UiProject(started), "files", "full")


def test_build_writes_every_state_and_a_manifest(started: Path) -> None:
    write_screen(started, "files", TEMPLATE, STATES)
    result = build_all(UiProject(started))
    assert "ui/build/screens/files/empty.html" in result.written
    assert "ui/build/screens/files/full.html" in result.written
    manifest = json.loads((started / "ui/build/manifest.json").read_text(encoding="utf-8"))
    assert manifest["screens"][0]["id"] == "files"
    assert manifest["screens"][0]["states"] == ["empty", "full"]
    assert manifest["themes"] == ["dark", "light"]
