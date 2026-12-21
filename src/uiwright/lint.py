"""uiw check: source rules on screen templates, rendered rules on every state and theme."""

import re
from dataclasses import dataclass, field

from uiwright.app_rules import app_findings, component_of
from uiwright.apps import AppType, screen_app
from uiwright.contrast import MIN_TEXT_CONTRAST, contrast_ratio
from uiwright.css_rules import Compound, HeightRule, height_rules, plain_rules, selector_matches
from uiwright.errors import RefusedError
from uiwright.flows import load_flows
from uiwright.htmltree import Element, parse
from uiwright.outputs import SPACING_FAMILIES, breakpoint_utilities, known_utilities
from uiwright.project import UiProject
from uiwright.render import Renderer, load_states
from uiwright.result import CommandResult, Problem
from uiwright.tokens import Tokens

RAW_COLOR = re.compile(
    r"(?<![\w&])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b"
    r"|\b(?:rgba?|hsla?|oklch|oklab|lab|lch|hwb)\("
)
CLASS_ATTR = re.compile(r'class="([^"]*)"')
KIT_CALL = re.compile(r"\bkit\.([A-Za-z_]\w*)\s*\(")
RAW_TAG = re.compile(r"<(button|input|select|textarea|table|dialog)\b", re.IGNORECASE)
INLINE_STYLE = re.compile(r"\sstyle\s*=", re.IGNORECASE)
COLOR_PREFIXES = ("bg-", "text-", "border-")
SPACING_PREFIXES = sorted((*SPACING_FAMILIES, "space-x", "space-y"), key=len, reverse=True)
KIT_FOR_TAG = {
    "button": "kit.button",
    "input": "kit.field or kit.checkbox",
    "select": "kit.select",
    "textarea": "kit.field",
    "table": "kit.table",
    "dialog": "kit.dialog",
}
FG_DECL = re.compile(r"(?<![-\w])color:\s*var\(--uiw-([\w-]+)\)")
BG_DECL = re.compile(r"background(?:-color)?:\s*var\(--uiw-([\w-]+)\)")
BREAKPOINT = re.compile(r"^(?:md|lg):")


@dataclass
class ColorRule:
    """A CSS rule reduced to what contrast needs: selector compounds, text and background token."""

    compounds: list[Compound]
    fg: str | None
    bg: str | None

    def matches(self, element: Element) -> bool:
        return selector_matches(self.compounds, element)


def color_rules(css: str) -> list[ColorRule]:
    """Rules with plain class and tag selectors that set a token color or background."""
    out: list[ColorRule] = []
    for compounds, body in plain_rules(css):
        fg = FG_DECL.search(body)
        bg = BG_DECL.search(body)
        if fg or bg:
            out.append(
                ColorRule(compounds, fg.group(1) if fg else None, bg.group(1) if bg else None)
            )
    return out


@dataclass
class Checker:
    project: UiProject
    renderer: Renderer
    problems: list[Problem] = field(default_factory=list)
    bodies: dict[tuple[str, str], str] = field(default_factory=dict)

    def add(self, file: str, line: int, rule: str, message: str, fix: str) -> None:
        self.problems.append(Problem(file=file, line=line, rule=rule, message=message, fix=fix))

    # Source rules -------------------------------------------------------------------------

    def check_source(self, screen_id: str) -> None:
        path = self.project.screens_dir / screen_id / "screen.html"
        rel = self.project.rel(path)
        app_type = screen_app(self.project, screen_id)
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            self.check_line(rel, number, line)
            self.check_components(rel, number, line, app_type)
            self.check_classes(rel, number, line, app_type)

    def check_line(self, rel: str, number: int, line: str) -> None:
        for match in RAW_COLOR.finditer(line):
            if not line[: match.start()].endswith('href="'):
                self.add(
                    rel,
                    number,
                    "raw-color",
                    f"raw color {match.group(0)!r}",
                    "use a semantic color class such as text-fg, bg-surface or border-line",
                )
        for tag in RAW_TAG.findall(line):
            self.add(
                rel,
                number,
                "raw-tag",
                f"raw <{tag.lower()}> outside the kit",
                f"use {KIT_FOR_TAG[tag.lower()]}",
            )
        if INLINE_STYLE.search(line):
            self.add(
                rel,
                number,
                "inline-style",
                "inline style attribute",
                "use uiw utility classes or a kit component",
            )

    def check_components(self, rel: str, number: int, line: str, app_type: AppType | None) -> None:
        kit = self.renderer.kit
        for name in KIT_CALL.findall(line):
            if name not in kit.names:
                usable = [n for n in kit.names if kit.suits(n, app_type)]
                self.add(
                    rel,
                    number,
                    "unknown-component",
                    f"kit.{name} is not in the kit",
                    f"use one of: {', '.join(sorted(usable))}",
                )
            elif not kit.suits(name, app_type):
                own = [f"kit.{c.name}" for c in kit.components if c.apps == [app_type]]
                self.add(
                    rel,
                    number,
                    "app-component",
                    f"kit.{name} is for {' and '.join(kit.component(name).apps)} apps, "
                    f"and this is a {app_type} screen",
                    f"use a shared component, or one made for {app_type}: {', '.join(own)}",
                )

    def check_classes(self, rel: str, number: int, line: str, app_type: AppType | None) -> None:
        tokens = self.renderer.tokens
        known = known_utilities(tokens)
        if app_type is AppType.WEB:
            known |= breakpoint_utilities(tokens)
        for cls in (c for value in CLASS_ATTR.findall(line) for c in value.split()):
            if any(ch in cls for ch in "{}%") or cls in known:
                continue
            if app_type and app_type is not AppType.WEB and BREAKPOINT.match(cls):
                self.add(
                    rel,
                    number,
                    "breakpoint",
                    f"{cls} is for web screens; a {app_type} screen has one size",
                    f"use {BREAKPOINT.sub('', cls)}",
                )
            else:
                self.check_class(rel, number, BREAKPOINT.sub("", cls) if app_type else cls)

    def check_class(self, rel: str, number: int, cls: str) -> None:
        steps = ", ".join(self.renderer.tokens.spacing)
        for prefix in SPACING_PREFIXES:
            if cls.startswith(prefix + "-"):
                self.add(
                    rel,
                    number,
                    "spacing-scale",
                    f"{cls} is not on the spacing scale",
                    f"use a step from the scale ({steps}), for example {prefix}-4",
                )
                return
        if "[#" in cls or RAW_COLOR.search(cls):
            return  # already reported as a raw color
        if cls.startswith(COLOR_PREFIXES):
            names = ", ".join(self.renderer.tokens.semantic_names[:6])
            self.add(
                rel,
                number,
                "unknown-token",
                f"{cls} names no token",
                f"use a semantic color ({names}, ...)",
            )
            return
        self.add(
            rel,
            number,
            "unknown-class",
            f"{cls} is not an uiw utility class",
            "use a class from ui/build/utilities.css or a kit component",
        )

    # Rendered rules -----------------------------------------------------------------------

    def body(self, screen_id: str, state: str) -> str | None:
        key = (screen_id, state)
        if key not in self.bodies:
            try:
                self.bodies[key] = self.renderer.framed(screen_id, state)[1]
            except RefusedError as error:
                file, line, message = _split_where(
                    str(error),
                    self.project.rel(self.project.screens_dir / screen_id / "screen.html"),
                )
                self.add(file, line, "render", message, "fix the template so it renders")
                self.bodies[key] = ""
        return self.bodies[key] or None

    def check_contrast(self, screen_id: str, states: list[str], rules: list[ColorRule]) -> None:
        tokens = self.renderer.tokens
        path = self.project.screens_dir / screen_id / "screen.html"
        source = path.read_text(encoding="utf-8").splitlines()
        seen: set[tuple[str, str, str]] = set()
        for theme in tokens.theme_names:
            for state in states:
                markup = self.body(screen_id, state)
                if markup is None:
                    continue
                for element in parse(markup).walk():
                    text = " ".join(element.text.split())
                    if not text or _exempt(element):
                        continue
                    fg, bg = _colors(element, rules)
                    key = (theme, fg, bg)
                    if key in seen:
                        continue
                    fg_hex, bg_hex = _hex(tokens, theme, fg), _hex(tokens, theme, bg)
                    if fg_hex is None or bg_hex is None:
                        continue
                    ratio = contrast_ratio(fg_hex, bg_hex)
                    if ratio < MIN_TEXT_CONTRAST:
                        seen.add(key)
                        self.add(
                            self.project.rel(path),
                            _line_of(source, element, text),
                            "contrast",
                            f'{ratio:.2f}:1 for "{text[:40]}" ({fg} on {bg}) in the {theme} '
                            f"theme, below {MIN_TEXT_CONTRAST}:1",
                            f"use a text color made for {bg}, such as fg or fg-muted on surfaces",
                        )

    def check_app(self, screen_id: str, states: list[str], heights: list[HeightRule]) -> None:
        """The rules of the screen's app type, on every state; each problem once per line."""
        app_type = screen_app(self.project, screen_id)
        if app_type is None:
            return
        path = self.project.screens_dir / screen_id / "screen.html"
        source = path.read_text(encoding="utf-8").splitlines()
        seen: set[tuple[int, str, str]] = set()
        for state in states:
            markup = self.body(screen_id, state)
            for found in app_findings(app_type, parse(markup), heights) if markup else []:
                line = _line_of_element(source, found.element) if found.element else 1
                key = (line, found.rule, found.message)
                if key not in seen:
                    seen.add(key)
                    self.add(self.project.rel(path), line, found.rule, found.message, found.fix)

    def check_flows(self) -> None:
        flows = load_flows(self.project)
        rel = self.project.rel(self.project.flows_file)
        lines = (
            self.project.flows_file.read_text(encoding="utf-8").splitlines()
            if self.project.flows_file.is_file()
            else []
        )
        screens = set(self.project.screen_ids())
        cursor = 0
        for flow in flows.flows:
            for step in flow.steps:
                cursor = _find_line(lines, f"control: {step.control}", cursor)
                where = cursor or 1
                missing = [s for s in (step.screen, step.to) if s not in screens]
                if missing:
                    self.add(
                        rel,
                        where,
                        "flow",
                        f"flow {flow.name!r}: no screen named {missing[0]!r}",
                        f"use one of: {', '.join(sorted(screens)) or 'no screens yet'}",
                    )
                    continue
                states = list(load_states(self.project, step.screen).states)
                if step.state and step.state not in states:
                    self.add(
                        rel,
                        where,
                        "flow",
                        f"flow {flow.name!r}: {step.screen} has no state {step.state!r}",
                        f"use one of: {', '.join(states)}",
                    )
                    continue
                look_in = [step.state] if step.state else states
                marker = f'data-uiw-id="{step.control}"'
                if not any(marker in (self.body(step.screen, s) or "") for s in look_in):
                    self.add(
                        rel,
                        where,
                        "flow",
                        f"flow {flow.name!r}: {step.screen} has no control {step.control!r}",
                        f"give the control id={step.control!r} on {step.screen}, or fix the flow",
                    )


def _split_where(message: str, default_file: str) -> tuple[str, int, str]:
    match = re.match(r"^(\S+\.html):(\d+): (.*)$", message, re.DOTALL)
    if match:
        return match.group(1), int(match.group(2)), match.group(3)
    return default_file, 1, message


def _exempt(element: Element) -> bool:
    """Disabled controls and hidden text have no contrast requirement."""
    return any(
        "disabled" in node.attrs or node.attrs.get("aria-hidden") == "true"
        for node in element.ancestors()
    )


def _colors(element: Element, rules: list[ColorRule]) -> tuple[str, str]:
    fg: str | None = None
    bg: str | None = None
    for node in element.ancestors():
        node_fg: str | None = None
        node_bg: str | None = None
        for rule in rules:
            if rule.matches(node):
                node_fg = rule.fg or node_fg
                node_bg = rule.bg or node_bg
        fg = fg or node_fg
        bg = bg or node_bg
        if fg and bg:
            break
    return fg or "fg", bg or "surface"


def _hex(tokens: Tokens, theme: str, name: str) -> str | None:
    if name in tokens.themes[theme]:
        return tokens.themes[theme][name]
    if name.startswith("color-"):
        return tokens.palette.get("color." + name.removeprefix("color-").replace("-", "."))
    return None


def _line_of(source: list[str], element: Element, text: str) -> int:
    needle = text[:25]
    for number, line in enumerate(source, start=1):
        if needle and needle in line:
            return number
    for node in element.ancestors():
        uiw_id = node.attrs.get("data-uiw-id")
        if uiw_id:
            for number, line in enumerate(source, start=1):
                if f'"{uiw_id}"' in line:
                    return number
    return 1


def _line_of_element(source: list[str], element: Element) -> int:
    """The source line that drew an element: by its id, its kit call, its classes or its text."""
    needles: list[str] = []
    for node in element.ancestors():
        attrs = node.attrs
        own = [f'"{attrs["data-uiw-id"]}"'] if attrs.get("data-uiw-id") else []
        if component_of(node):
            own.append(f"kit.{component_of(node)}(")
        elif attrs.get("class"):
            own.append(f'class="{attrs["class"]}"')
        needles += own
    for needle in needles:
        for number, line in enumerate(source, start=1):
            if needle in line:
                return number
    return 1


def _find_line(lines: list[str], needle: str, after: int) -> int:
    for index in range(after, len(lines)):
        if needle in lines[index]:
            return index + 1
    return after


def check_project(project: UiProject, screen: str | None = None) -> CommandResult:
    """Run every rule on every screen (or one), every state and every theme."""
    renderer = Renderer.open(project)
    checker = Checker(project, renderer)
    rules = _utility_rules(renderer) + color_rules(renderer.kit.css)
    heights = height_rules(renderer.kit.css)
    screen_ids = [project.require_screen(screen).name] if screen else project.screen_ids()
    state_count = 0
    for screen_id in screen_ids:
        checker.check_source(screen_id)
        states = list(load_states(project, screen_id).states)
        state_count += len(states)
        checker.check_contrast(screen_id, states, rules)
        checker.check_app(screen_id, states, heights)
    if screen is None:
        checker.check_flows()
    problems = sorted(checker.problems, key=lambda p: (p.file, p.line, p.rule))
    themes = " and ".join(renderer.tokens.theme_names)
    if problems:
        files = len({p.file for p in problems})
        summary = f"{len(problems)} problems in {files} files"
    else:
        summary = (
            f"No problems in {len(screen_ids)} screens ({state_count} states, checked in {themes})"
        )
    return CommandResult(command="check", summary=summary, problems=problems)


def _utility_rules(renderer: Renderer) -> list[ColorRule]:
    out: list[ColorRule] = []
    for name in renderer.tokens.semantic_names:
        out.append(ColorRule([(None, frozenset({f"text-{name}"}))], name, None))
        out.append(ColorRule([(None, frozenset({f"bg-{name}"}))], None, name))
    return out
