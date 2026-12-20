"""The starter component kit (KIT-01)."""

import re
from pathlib import Path

import pytest

from figma_lite.kit import KIT_COMPONENTS, load_kit, render_snippet
from figma_lite.project import UiProject


def test_kit_lists_twelve_components_each_with_a_macro(started: Path) -> None:
    kit = load_kit(UiProject(started))
    assert [c.name for c in kit.components] == list(KIT_COMPONENTS)
    assert len(kit.components) == 12
    for component in kit.components:
        assert component.usage, component.name
        assert (started / "ui/kit" / f"{component.name}.html").is_file()


@pytest.mark.parametrize("name", KIT_COMPONENTS)
def test_every_component_renders_with_its_mark(started: Path, name: str) -> None:
    kit = load_kit(UiProject(started))
    html = render_snippet(UiProject(started), kit.example(name))
    assert f'data-fl-component="{name}"' in html


def test_button_variant_state_and_id(started: Path) -> None:
    html = render_snippet(
        UiProject(started),
        '{{ kit.button("Load", variant="secondary", state="disabled", id="load") }}',
    )
    assert 'data-fl-id="load"' in html
    assert "fl-btn--secondary" in html
    assert re.search(r"<button[^>]* disabled", html)


def test_field_error_is_announced(started: Path) -> None:
    html = render_snippet(
        UiProject(started),
        '{{ kit.field("Object", "object", error="Pick an object", id="obj") }}',
    )
    assert 'aria-invalid="true"' in html
    assert "Pick an object" in html


def test_table_shows_its_empty_message_with_no_rows(started: Path) -> None:
    html = render_snippet(
        UiProject(started),
        '{{ kit.table(["Name", "Rows"], [], empty="No files yet") }}',
    )
    assert "No files yet" in html


def test_card_wraps_its_body(started: Path) -> None:
    html = render_snippet(
        UiProject(started), '{% call kit.card("Summary") %}<p>Body text</p>{% endcall %}'
    )
    assert "Summary" in html
    assert "<p>Body text</p>" in html


def test_kit_escapes_data(started: Path) -> None:
    html = render_snippet(UiProject(started), '{{ kit.badge("<script>x</script>") }}')
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
