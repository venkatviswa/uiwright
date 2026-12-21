"""Read the plain rules of a kit stylesheet: selectors of tags and classes, and what they set."""

import re
from dataclasses import dataclass

from uiwright.htmltree import Element

COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
AT_BLOCK = re.compile(r"@[^{};]+\{(?:[^{}]*\{[^}]*\})*[^{}]*\}")
CSS_RULE = re.compile(r"([^{}]+)\{([^}]*)\}")
COMPOUND = re.compile(r"^([a-z][a-z0-9]*)?((?:\.[\w-]+)*)$")
MIN_HEIGHT = re.compile(r"(?<![-\w])min-height:\s*([\d.]+)px")

Compound = tuple[str | None, frozenset[str]]


def _compound_matches(compound: Compound, element: Element) -> bool:
    tag, classes = compound
    return (tag is None or tag == element.tag) and classes <= set(element.classes)


def selector_matches(compounds: list[Compound], element: Element) -> bool:
    """Whether a descendant selector, outermost compound first, matches this element."""
    *outer, last = compounds
    if not _compound_matches(last, element):
        return False
    node = element.parent
    for compound in reversed(outer):
        while node is not None and not _compound_matches(compound, node):
            node = node.parent
        if node is None:
            return False
        node = node.parent
    return True


def plain_rules(css: str) -> list[tuple[list[Compound], str]]:
    """(selector, declarations) for every rule outside an @ block with a plain selector."""
    out: list[tuple[list[Compound], str]] = []
    for selectors, body in CSS_RULE.findall(AT_BLOCK.sub("", COMMENT.sub("", css))):
        for selector in selectors.split(","):
            parsed = [COMPOUND.match(part) for part in selector.split()]
            if not parsed or any(m is None for m in parsed):
                continue
            compounds = [
                (m.group(1), frozenset(c for c in m.group(2).split(".") if c))
                for m in parsed
                if m is not None
            ]
            out.append((compounds, body))
    return out


@dataclass(frozen=True)
class HeightRule:
    """A rule that sets a minimum height in pixels."""

    compounds: list[Compound]
    height: float

    @property
    def weight(self) -> tuple[int, int]:
        """CSS specificity for plain selectors: classes first, then tags."""
        return (
            sum(len(classes) for _, classes in self.compounds),
            sum(1 for tag, _ in self.compounds if tag),
        )


def height_rules(css: str) -> list[HeightRule]:
    return [
        HeightRule(compounds, float(found.group(1)))
        for compounds, body in plain_rules(css)
        if (found := MIN_HEIGHT.search(body))
    ]


def min_height(element: Element, rules: list[HeightRule]) -> float | None:
    """The min-height CSS would give this element: the most specific rule, the last one on a tie."""
    hits = [r for r in rules if selector_matches(r.compounds, element)]
    if not hits:
        return None
    best = max(range(len(hits)), key=lambda i: (hits[i].weight, i))
    return hits[best].height
