"""uiw check rules that depend on the app type (CHK-06): one failing and one passing case each."""

from pathlib import Path

import pytest

from tests.conftest import write_screen
from uiwright.apps import AppType
from uiwright.init import init_project
from uiwright.kit import load_kit
from uiwright.lint import check_project, color_rules
from uiwright.project import UiProject
from uiwright.result import Problem

STATES = "title: T\nstates:\n  full: {}\n"
MENU = '{{ kit.menu_bar(["File", "Help"]) }}\n'
SHELL = {
    "desktop": f"<main>\n{MENU}%s\n</main>\n",
    "web": '<main>\n<h1 class="text-xl">Title</h1>\n%s\n</main>\n',
    "mobile": '<main>\n{{ kit.nav_bar("Title") }}\n%s\n</main>\n',
}


def problems(root: Path, app_type: str, snippet: str) -> list[Problem]:
    """Problems for one screen of this type; the snippet is on line 3."""
    init_project(root, AppType(app_type))
    write_screen(root, "home", SHELL[app_type] % snippet, STATES)
    return check_project(UiProject(root)).problems


def found(root: Path, app_type: str, snippet: str) -> list[tuple[int, str]]:
    return [(p.line, p.rule) for p in problems(root, app_type, snippet)]


@pytest.mark.parametrize("app_type", ["desktop", "web", "mobile"])
def test_every_kit_example_passes_on_its_own_app_types(workdir: Path, app_type: str) -> None:
    init_project(workdir, AppType(app_type))
    project = UiProject(workdir)
    kit = load_kit(project)
    names = [n for n in kit.names if kit.suits(n, AppType(app_type))]
    examples = [
        f'<div class="hidden lg:flex">{kit.example(n)}</div>'
        if n == "nav_rail" and app_type == "web"
        else kit.example(n)
        for n in names
    ]
    heading = '<h1 class="text-xl">Kit</h1>\n' if app_type == "web" else ""
    write_screen(
        workdir, "gallery", f"<main>\n{heading}" + "\n".join(examples) + "\n</main>\n", STATES
    )
    assert [p.as_text() for p in check_project(project).problems] == []


@pytest.mark.parametrize(
    ("app_type", "call", "suggests"),
    [
        ("mobile", 'kit.table(["A"], [])', "kit.list"),
        ("web", 'kit.tab_bar([{"label": "A"}, {"label": "B"}])', "kit.site_header"),
        ("desktop", 'kit.nav_bar("A")', "kit.menu_bar"),
    ],
)
def test_component_made_for_another_app_type_fails(
    workdir: Path, app_type: str, call: str, suggests: str
) -> None:
    hits = [
        p for p in problems(workdir, app_type, "{{ " + call + " }}") if p.rule == "app-component"
    ]
    assert [p.line for p in hits] == [3]
    assert suggests in hits[0].fix


@pytest.mark.parametrize("app_type", ["desktop", "mobile"])
def test_breakpoint_classes_are_for_web_screens(workdir: Path, app_type: str) -> None:
    assert (3, "breakpoint") in found(workdir, app_type, '<p class="md:flex">x</p>')


def test_breakpoint_classes_pass_on_web_and_still_follow_the_scale(workdir: Path) -> None:
    assert found(workdir, "web", '<p class="p-2 md:p-4 lg:p-6">x</p>') == []
    write_screen(workdir, "home", SHELL["web"] % '<p class="md:p-5">x</p>', STATES)
    result = check_project(UiProject(workdir)).problems
    assert [(p.line, p.rule) for p in result] == [(3, "spacing-scale")]


def test_web_columns_start_as_one_on_a_phone(workdir: Path) -> None:
    assert found(workdir, "web", '<div class="grid grid-cols-3">x</div>') == [(3, "breakpoint")]
    good = '<div class="grid grid-cols-1 md:grid-cols-3">x</div>'
    write_screen(workdir, "home", SHELL["web"] % good, STATES)
    assert check_project(UiProject(workdir)).problems == []


def test_web_nav_rail_is_hidden_on_a_phone(workdir: Path) -> None:
    rail = '{{ kit.nav_rail([{"label": "Home"}], id="nav") }}'
    assert (3, "breakpoint") in found(workdir, "web", rail)
    write_screen(
        workdir, "home", SHELL["web"] % f'<div class="hidden lg:block">{rail}</div>', STATES
    )
    assert check_project(UiProject(workdir)).problems == []


def test_web_page_has_one_heading(workdir: Path) -> None:
    init_project(workdir, AppType.WEB)
    write_screen(workdir, "home", '<main>\n<p class="p-2">x</p>\n</main>\n', STATES)
    assert [p.rule for p in check_project(UiProject(workdir)).problems] == ["page-heading"]


def test_desktop_window_has_a_menu_bar(workdir: Path) -> None:
    init_project(workdir, AppType.DESKTOP)
    write_screen(workdir, "home", '<main>\n<p class="p-2">x</p>\n</main>\n', STATES)
    assert [p.rule for p in check_project(UiProject(workdir)).problems] == ["menu-bar"]


@pytest.mark.parametrize(
    ("snippet", "says"),
    [
        ('{{ kit.button("Go", size="sm", id="go") }}', "28"),
        ('<a href="#" class="text-accent-fg">More</a>', "no height"),
    ],
)
def test_small_tap_targets_fail(workdir: Path, snippet: str, says: str) -> None:
    hits = [p for p in problems(workdir, "mobile", snippet) if p.rule == "tap-target"]
    assert [p.line for p in hits] == [3]
    assert says in hits[0].message
    assert "44" in hits[0].message


def test_checkbox_is_measured_with_its_label(workdir: Path) -> None:
    assert found(workdir, "mobile", '{{ kit.checkbox("Keep", "keep", id="keep") }}') == []


def test_tab_bar_holds_two_to_five_places(workdir: Path) -> None:
    items = ", ".join(f'{{"label": "P{n}"}}' for n in range(6))
    assert (3, "tab-bar") in found(workdir, "mobile", "{{ kit.tab_bar([" + items + "]) }}")


def test_fixed_parts_would_leave_the_safe_area(workdir: Path) -> None:
    assert (3, "safe-area") in found(workdir, "mobile", '<div class="fixed bottom-0">x</div>')


def test_project_with_no_type_gets_none_of_these_rules(started: Path) -> None:
    body = (
        '<main>\n{{ kit.button("Go", size="sm") }}\n<div class="grid grid-cols-3">x</div>\n'
        '{{ kit.nav_rail([{"label": "Home"}]) }}\n<div class="fixed bottom-0">x</div>\n</main>\n'
    )
    write_screen(started, "home", body, STATES)
    assert check_project(UiProject(started)).problems == []
    write_screen(started, "home", '<main>\n<p class="md:flex">x</p>\n</main>\n', STATES)
    assert [p.rule for p in check_project(UiProject(started)).problems] == ["unknown-class"]


def test_a_rule_after_a_css_comment_is_read() -> None:
    css = "/* note */\n.a { color: var(--uiw-fg); }\n@media (min-width: 1px) { .b { color: var(--uiw-fg); } }"
    assert [r.compounds for r in color_rules(css)] == [[(None, frozenset({"a"}))]]
