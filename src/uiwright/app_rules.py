"""Rules for one app type, run by uiw check on a rendered, framed screen (CHK-06, ADR-0006)."""

import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass

from uiwright.apps import MIN_TAP_TARGET, AppType
from uiwright.css_rules import HeightRule, min_height
from uiwright.htmltree import Element

TAPPABLE = {"a", "button", "input", "select", "textarea"}
COLUMNS = re.compile(r"^grid-cols-([2-9])$")
SHOWN_FROM = re.compile(r"^(?:md|lg):(?:block|flex|grid)$")
MIN_TABS, MAX_TABS = 2, 5


@dataclass(frozen=True)
class Finding:
    """One broken rule; the caller turns the element into a line of the screen's source."""

    element: Element | None
    rule: str
    message: str
    fix: str


def visible(root: Element) -> list[Element]:
    """Every element a person can see or reach: not aria-hidden, not in the frame."""
    if root.attrs.get("aria-hidden") == "true":
        return []
    return [root, *(node for child in root.children for node in visible(child))]


def component_of(element: Element) -> str | None:
    return element.attrs.get("data-uiw-component")


def _desktop(nodes: list[Element], _: list[HeightRule]) -> Iterator[Finding]:
    if not any(component_of(n) == "menu_bar" for n in nodes):
        yield Finding(
            None,
            "menu-bar",
            "a desktop window with no menu bar",
            "start the screen with kit.menu_bar, so every command has a place in a menu",
        )


def _web(nodes: list[Element], _: list[HeightRule]) -> Iterator[Finding]:
    headings = [n for n in nodes if n.tag == "h1"]
    if len(headings) != 1:
        yield Finding(
            headings[1] if headings else None,
            "page-heading",
            f"a web page with {len(headings)} main headings",
            "give the page exactly one <h1> that names it",
        )
    for node in nodes:
        wide = next((m for c in node.classes if (m := COLUMNS.match(c))), None)
        if wide:
            yield Finding(
                node,
                "breakpoint",
                f"{wide.group(0)} squeezes {wide.group(1)} columns onto a phone",
                f"start with grid-cols-1 and add md:{wide.group(0)}",
            )
        if component_of(node) == "nav_rail" and not _hidden_on_a_phone(node):
            yield Finding(
                node,
                "breakpoint",
                "the nav rail takes more than half of a phone's width",
                'wrap it in <div class="hidden lg:block"> and give phones kit.site_header',
            )


def _hidden_on_a_phone(element: Element) -> bool:
    return any(
        "hidden" in node.classes and any(SHOWN_FROM.match(c) for c in node.classes)
        for node in element.ancestors()
    )


def _mobile(nodes: list[Element], heights: list[HeightRule]) -> Iterator[Finding]:
    for node in nodes:
        if node.tag in TAPPABLE:
            yield from _tap_target(node, heights)
        if component_of(node) == "tab_bar":
            places = sum(1 for child in node.children if child.tag == "a")
            if not MIN_TABS <= places <= MAX_TABS:
                yield Finding(
                    node,
                    "tab-bar",
                    f"a tab bar with {places} places",
                    f"keep {MIN_TABS} to {MAX_TABS}; move the rest into a list",
                )
        if "fixed" in node.classes:
            yield Finding(
                node,
                "safe-area",
                "a fixed part can sit under the status bar or the home indicator",
                "place it in the column (flex flex-col h-full) so it stays in the safe area",
            )


def _tap_target(node: Element, heights: list[HeightRule]) -> Iterator[Finding]:
    measured = node
    if node.attrs.get("type") in ("checkbox", "radio"):  # tapped together with its label
        measured = next((n for n in node.ancestors() if component_of(n)), node)
    height = min_height(measured, heights)
    if height is not None and height >= MIN_TAP_TARGET:
        return
    size = f"{height:g} high" if height is not None else "given no height"
    yield Finding(
        node,
        "tap-target",
        f"a <{node.tag}> {size}, below the {MIN_TAP_TARGET} a finger needs",
        "use a kit component at size md, or set min-height in ui/kit/kit.css under .uiw-app--mobile",
    )


RULES: dict[AppType, Callable[[list[Element], list[HeightRule]], Iterator[Finding]]] = {
    AppType.DESKTOP: _desktop,
    AppType.WEB: _web,
    AppType.MOBILE: _mobile,
}


def app_findings(app_type: AppType, page: Element, heights: list[HeightRule]) -> list[Finding]:
    """Every rule this app type adds that the page breaks."""
    return list(RULES[app_type](visible(page), heights))
