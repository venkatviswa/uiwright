"""fl check: one failing and one passing case per rule (CHK-01 to CHK-05, FLW-01)."""

from pathlib import Path

import pytest

from figma_lite.contrast import contrast_ratio
from figma_lite.errors import RefusedError
from figma_lite.kit import load_kit
from figma_lite.lint import check_project
from figma_lite.project import UiProject
from tests.conftest import write_screen

STATES = "title: T\nstates:\n  full: {}\n"
CLEAN = '<main class="p-4 bg-surface"><h1 class="text-lg text-fg">Hello</h1>\n{{ kit.button("Go", id="go") }}\n</main>\n'


def rules(root: Path) -> list[tuple[str, int, str]]:
    result = check_project(UiProject(root))
    return [(p.file, p.line, p.rule) for p in result.problems]


def test_clean_screen_has_no_problems(started: Path) -> None:
    write_screen(started, "home", CLEAN, STATES)
    result = check_project(UiProject(started))
    assert result.problems == []
    assert result.ok
    assert "No problems" in result.summary


def test_every_kit_example_passes_in_both_themes(started: Path) -> None:
    kit = load_kit(UiProject(started))
    body = "\n".join(kit.example(name) for name in kit.names)
    write_screen(started, "gallery", f'<main class="p-4">\n{body}\n</main>\n', STATES)
    assert rules(started) == []


@pytest.mark.parametrize(
    "snippet",
    [
        '<p class="text-fg" title="#1a73e8">x</p>',
        "<p>{{ 'rgb(10, 20, 30)' }}</p>",
        '<p class="text-[#ff0000]">x</p>',
        "<p>oklch(0.5 0.1 200)</p>",
    ],
)
def test_raw_colors_fail(started: Path, snippet: str) -> None:
    write_screen(started, "home", f"<main>\n{snippet}\n</main>\n", STATES)
    assert ("ui/screens/home/screen.html", 2, "raw-color") in rules(started)


def test_link_fragment_is_not_a_color(started: Path) -> None:
    write_screen(
        started, "home", '<main>\n<a href="#add" class="text-accent-fg">Add</a>\n</main>\n', STATES
    )
    assert rules(started) == []


@pytest.mark.parametrize("cls", ["p-5", "gap-[13px]", "mt-7"])
def test_spacing_off_the_scale_fails(started: Path, cls: str) -> None:
    write_screen(started, "home", f'<main>\n<div class="{cls}">x</div>\n</main>\n', STATES)
    assert ("ui/screens/home/screen.html", 2, "spacing-scale") in rules(started)


def test_unknown_component_fails(started: Path) -> None:
    write_screen(started, "home", "<main>\n{{ kit.slider(5) }}\n</main>\n", STATES)
    assert ("ui/screens/home/screen.html", 2, "unknown-component") in rules(started)


@pytest.mark.parametrize("tag", ["button", "input", "select", "textarea", "table", "dialog"])
def test_raw_interactive_tags_fail(started: Path, tag: str) -> None:
    write_screen(started, "home", f"<main>\n<{tag}></{tag}>\n</main>\n", STATES)
    assert ("ui/screens/home/screen.html", 2, "raw-tag") in rules(started)


def test_inline_style_fails(started: Path) -> None:
    write_screen(started, "home", '<main>\n<p style="margin: 3px">x</p>\n</main>\n', STATES)
    assert ("ui/screens/home/screen.html", 2, "inline-style") in rules(started)


def test_color_class_naming_no_token_fails(started: Path) -> None:
    write_screen(started, "home", '<main>\n<p class="text-blue-600">x</p>\n</main>\n', STATES)
    assert ("ui/screens/home/screen.html", 2, "unknown-token") in rules(started)


def test_other_unknown_class_fails(started: Path) -> None:
    write_screen(started, "home", '<main>\n<p class="fl-btn">x</p>\n</main>\n', STATES)
    assert ("ui/screens/home/screen.html", 2, "unknown-class") in rules(started)


def test_low_contrast_fails_in_each_theme(started: Path) -> None:
    write_screen(
        started, "home", '<main>\n<p class="text-accent-soft">Faint</p>\n</main>\n', STATES
    )
    result = check_project(UiProject(started))
    contrast = [p for p in result.problems if p.rule == "contrast"]
    assert {p.message.split(" theme")[0].split()[-1] for p in contrast} == {"light", "dark"}
    assert all(p.line == 2 for p in contrast)
    assert "4.5:1" in contrast[0].message


def test_problem_text_has_file_line_rule_and_fix(started: Path) -> None:
    write_screen(started, "home", '<main>\n<p style="color: red">x</p>\n</main>\n', STATES)
    problem = check_project(UiProject(started)).problems[0]
    text = problem.as_text()
    assert text.startswith("ui/screens/home/screen.html:2: [")
    assert "Fix:" in text


def test_flow_with_missing_control_fails(started: Path) -> None:
    write_screen(started, "home", CLEAN, STATES)
    write_screen(started, "next", CLEAN, STATES)
    (started / "ui/flows/flows.yaml").write_text(
        "flows:\n  - name: Go on\n    steps:\n      - {screen: home, control: go, to: next}\n"
        "      - {screen: next, control: nope, to: home}\n",
        encoding="utf-8",
    )
    found = rules(started)
    assert ("ui/flows/flows.yaml", 5, "flow") in found
    assert len([r for r in found if r[2] == "flow"]) == 1


def test_flow_with_missing_screen_fails(started: Path) -> None:
    write_screen(started, "home", CLEAN, STATES)
    (started / "ui/flows/flows.yaml").write_text(
        "flows:\n  - name: Go\n    steps:\n      - {screen: home, control: go, to: gone}\n",
        encoding="utf-8",
    )
    assert ("ui/flows/flows.yaml", 4, "flow") in rules(started)


def test_bad_flows_file_is_refused(started: Path) -> None:
    (started / "ui/flows/flows.yaml").write_text("flows: 3\n", encoding="utf-8")
    with pytest.raises(RefusedError, match=r"flows\.yaml"):
        check_project(UiProject(started))


def test_contrast_ratio_matches_wcag() -> None:
    assert contrast_ratio("#000000", "#ffffff") == pytest.approx(21.0)
    assert contrast_ratio("#777777", "#ffffff") == pytest.approx(4.48, abs=0.01)
