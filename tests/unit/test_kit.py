"""The starter component kit (KIT-01)."""

import re
from pathlib import Path

import pytest

from uiwright.apps import AppType
from uiwright.kit import APP_COMPONENTS, KIT_COMPONENTS, load_kit, render_snippet
from uiwright.project import UiProject

ALL_COMPONENTS = (*KIT_COMPONENTS, *(n for names in APP_COMPONENTS.values() for n in names))


def test_kit_lists_every_component_with_a_macro(started: Path) -> None:
    kit = load_kit(UiProject(started))
    assert [c.name for c in kit.components] == list(ALL_COMPONENTS)
    assert len(KIT_COMPONENTS) == 12
    assert len(kit.components) == 24
    for component in kit.components:
        assert component.usage, component.name
        assert (started / "ui/kit" / f"{component.name}.html").is_file()


@pytest.mark.parametrize("name", ALL_COMPONENTS)
def test_every_component_renders_with_its_mark(started: Path, name: str) -> None:
    kit = load_kit(UiProject(started))
    html = render_snippet(UiProject(started), kit.example(name))
    assert f'data-uiw-component="{name}"' in html


def test_app_components_say_which_app_they_are_for(started: Path) -> None:
    kit = load_kit(UiProject(started))
    for app_type, names in APP_COMPONENTS.items():
        for name in names:
            assert kit.component(name).apps == [app_type]
    assert kit.component("button").apps == []
    assert kit.component("nav_rail").apps == ["desktop", "web"]
    assert kit.component("table").apps == ["desktop", "web"]
    assert not kit.suits("tab_bar", AppType.WEB)
    assert kit.suits("tab_bar", None)


def test_button_variant_state_and_id(started: Path) -> None:
    html = render_snippet(
        UiProject(started),
        '{{ kit.button("Load", variant="secondary", state="disabled", id="load") }}',
    )
    assert 'data-uiw-id="load"' in html
    assert "uiw-btn--secondary" in html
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


def test_kit_shown_for_a_project_follows_its_app_types(started: Path) -> None:
    kit = load_kit(UiProject(started))
    shown = {t: {c.name for c in kit.shown_for({t})} for t in (None, *AppType)}
    assert shown[None] == set(KIT_COMPONENTS)
    assert "tab_bar" in shown[AppType.MOBILE]
    assert "table" not in shown[AppType.MOBILE]
    assert "menu_bar" in shown[AppType.DESKTOP]
    assert "site_header" not in shown[AppType.DESKTOP]
    both = {c.name for c in kit.shown_for({AppType.WEB, AppType.MOBILE})}
    assert {"tab_bar", "site_header", "table"} <= both
