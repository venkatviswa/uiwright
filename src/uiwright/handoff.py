"""uiw handoff: an approved screen as Markdown and JSON for a coding agent (HND-01)."""

import json
import re
from typing import Any

from uiwright.apps import APP_LABELS, AppType, screen_app
from uiwright.contrast import MIN_TEXT_CONTRAST
from uiwright.errors import RefusedError
from uiwright.flows import load_flows
from uiwright.gate import approval_states, require_current
from uiwright.htmltree import Element, parse
from uiwright.native import ACCEPTANCE, BUILD, build_with, sizes_data
from uiwright.project import UiProject
from uiwright.render import Renderer, classes_in, load_states, screen_notes
from uiwright.result import CommandResult
from uiwright.screenshot import screenshot_paths

LANDMARKS = {
    "main",
    "header",
    "nav",
    "section",
    "aside",
    "footer",
    "form",
    "h1",
    "h2",
    "h3",
    "ul",
    "ol",
}
INTENT = re.compile(r"^Intent:\s*(\S+)", re.MULTILINE)
BUILD_NAMES = {"web": "Web", "qt": "Qt", "swiftui": "SwiftUI"}
VARIANT = re.compile(r"uiw-(?:btn|badge|toast|dialog)--([a-z]+)")


def _layout(element: Element) -> list[dict[str, Any]]:
    """Landmarks, headings and kit components, nested; other wrappers are skipped over."""
    out: list[dict[str, Any]] = []
    for child in element.children:
        component = child.attrs.get("data-uiw-component")
        if component:
            node: dict[str, Any] = {"component": component}
            if child.attrs.get("data-uiw-id"):
                node["id"] = child.attrs["data-uiw-id"]
            out.append(node)
        elif child.tag in LANDMARKS:
            node = {"tag": child.tag}
            layout_classes = [c for c in child.classes if not c.startswith("uiw-")]
            if layout_classes:
                node["classes"] = layout_classes
            text = " ".join(child.text.split())
            if text:
                node["text"] = text[:80]
            inner = _layout(child)
            if inner:
                node["children"] = inner
            out.append(node)
        else:
            out.extend(_layout(child))
    return out


def _text_of(element: Element) -> str:
    return " ".join(" ".join(node.text.split()) for node in element.walk() if node.text.strip())


def _components(bodies: dict[str, str]) -> list[dict[str, Any]]:
    found: dict[tuple[str, str], dict[str, Any]] = {}
    for state, markup in bodies.items():
        for node in parse(markup).walk():
            component = node.attrs.get("data-uiw-component")
            if not component:
                continue
            uiw_id = node.attrs.get("data-uiw-id", "")
            key = (component, uiw_id or _text_of(node)[:40])
            entry = found.setdefault(key, {"component": component, "states": []})
            if uiw_id:
                entry["id"] = uiw_id
            variant = VARIANT.search(node.attrs.get("class", ""))
            if variant:
                entry["variant"] = variant.group(1)
            entry.setdefault("label", _text_of(node)[:60])
            if state not in entry["states"]:
                entry["states"].append(state)
    return list(found.values())


def _tokens(renderer: Renderer, bodies: dict[str, str]) -> dict[str, list[str]]:
    classes = set().union(*(classes_in(m) for m in bodies.values()))
    semantic = renderer.tokens.semantic_names
    colors = sorted(
        {
            c.split("-", 1)[1]
            for c in classes
            if c.startswith(("bg-", "text-", "border-")) and c.split("-", 1)[1] in semantic
        }
        | {"fg", "surface"}
    )
    spacing = sorted(
        {
            c.rsplit("-", 1)[1]
            for c in classes
            if re.match(r"^(p|px|py|pt|pb|pl|pr|m|mx|my|mt|mb|ml|mr|gap|gap-x|gap-y)-\d+$", c)
        },
        key=int,
    )
    sizes = sorted(
        c.split("-", 1)[1]
        for c in classes
        if c.startswith("text-") and c.split("-", 1)[1] in renderer.tokens.font_sizes
    )
    return {
        "colors": colors,
        "spacing": spacing,
        "font_sizes": sizes,
        "utility_classes": sorted(classes),
    }


def _build(screen: str, states: list[str], app_type: AppType | None) -> dict[str, Any]:
    rendered = {"rendered": [f"ui/build/screens/{screen}/{state}.html" for state in states]}
    if app_type:
        return {**rendered, **BUILD[app_type]}
    return {
        **rendered,
        "web": "ui/build/tokens.css, ui/build/utilities.css (or tailwind.theme.js) and the kit "
        "macros in ui/kit/",
        "qt": "ui/build/theme-light.qss, ui/build/theme-dark.qss and ui/build/tokens.py",
    }


def handoff_data(project: UiProject, screen: str, renderer: Renderer) -> dict[str, Any]:
    approval = require_current(project, screen)
    states = load_states(project, screen)
    bodies = {state: renderer.body(screen, state)[1] for state in states.states}
    notes_path = project.screens_dir / screen / "notes.md"
    notes_text = notes_path.read_text(encoding="utf-8") if notes_path.is_file() else ""
    intent = INTENT.search(notes_text)
    layout_state = max(states.states, key=lambda s: bodies[s].count("data-uiw-component"))
    interactions = [
        {"flow": flow.name, "control": step.control, "to": step.to}
        for flow in load_flows(project).flows
        for step in flow.steps
        if step.screen == screen
    ]
    components = _components(bodies)
    tokens: dict[str, Any] = _tokens(renderer, bodies)
    app_type = screen_app(project, screen)
    if app_type:
        for component in components:
            component["build_with"] = build_with(app_type, component["component"])
    if app_type is AppType.MOBILE:
        tokens["color_values"] = {
            name: {theme: renderer.tokens.themes[theme][name] for theme in renderer.tokens.themes}
            for name in renderer.tokens.semantic_names
        }
    names = list(states.states)
    return {
        "screen": screen,
        "title": states.title,
        "app_type": app_type,
        "sizes": sizes_data(app_type) if app_type else [],
        "purpose": screen_notes(project.screens_dir / screen),
        "intent": intent.group(1) if intent else None,
        "approval": {"by": approval.by, "at": approval.at, "hash": approval.hash},
        "states": names,
        "state_data": {k: sorted(v) for k, v in states.states.items()},
        "layout": _layout(parse(bodies[layout_state])),
        "layout_state": layout_state,
        "components": components,
        "tokens": tokens,
        "interactions": interactions,
        "accessibility": [
            f"Text contrast is at least {MIN_TEXT_CONTRAST}:1 in "
            f"{' and '.join(renderer.tokens.theme_names)} (uiw check passed at approval).",
            "Fields and selects have visible labels tied to their inputs; errors set aria-invalid.",
            "Focus is shown with a 2px accent outline on buttons, inputs, tabs and nav items.",
            "Disabled controls use the disabled attribute; loading buttons set aria-busy.",
        ],
        "acceptance": _acceptance(screen, states.title, names, components, interactions, app_type),
        "screenshots": [
            project.rel(path)
            for _, paths in screenshot_paths(
                project, screen, names, renderer.tokens.theme_names, app_type
            )
            for path in paths
            if path.is_file()
        ],
        "build": _build(screen, names, app_type),
    }


def _acceptance(
    screen: str,
    title: str,
    states: list[str],
    components: list[dict[str, Any]],
    interactions: list[dict[str, Any]],
    app_type: AppType | None,
) -> list[str]:
    act = "Tapping" if app_type is AppType.MOBILE else "Clicking"
    checks = [f"The {title} screen ({screen}) has the states: {', '.join(states)}."]
    ids = [c["id"] for c in components if c.get("id")]
    if ids:
        checks.append(f"These controls exist with these ids: {', '.join(sorted(set(ids)))}.")
    checks.extend(f"{act} {i['control']} leads to {i['to']} ({i['flow']})." for i in interactions)
    checks.append(
        "Only kit components and token values are used; no raw colors or off-scale spacing."
    )
    checks.append("Each state matches its rendered page in ui/build/screens/ in light and dark.")
    return checks + (ACCEPTANCE[app_type] if app_type else [])


def _app_lines(d: dict[str, Any]) -> list[str]:
    """The app type section; nothing for a project without one."""
    if d["app_type"] is None:
        return []
    sizes = ", ".join(f"{s['name']} {s['width']} by {s['height']}" for s in d["sizes"])
    return [
        "## App type",
        "",
        f"{APP_LABELS[d['app_type']]}, drawn at {sizes}. The window, browser bar or phone around "
        "the mockup is not part of the screen; do not build it.",
        "",
    ]


def _color_lines(tokens: dict[str, Any]) -> list[str]:
    values: dict[str, dict[str, str]] = tokens.get("color_values", {})
    if not values:
        return []
    themes = list(next(iter(values.values())))
    return [
        "",
        f"| Color | {' | '.join(themes)} |",
        "|---|" + "---|" * len(themes),
        *[f"| {n} | {' | '.join(v[t] for t in themes)} |" for n, v in values.items()],
    ]


def _markdown(d: dict[str, Any]) -> str:
    def layout_lines(nodes: list[dict[str, Any]], depth: int = 0) -> list[str]:
        lines: list[str] = []
        for n in nodes:
            pad = "  " * depth
            if "component" in n:
                lines.append(
                    f"{pad}- kit.{n['component']}" + (f" `{n['id']}`" if n.get("id") else "")
                )
            else:
                extra = f" ({' '.join(n['classes'])})" if n.get("classes") else ""
                text = f": {n['text']}" if n.get("text") else ""
                lines.append(f"{pad}- <{n['tag']}>{extra}{text}")
            lines.extend(layout_lines(n.get("children", []), depth + 1))
        return lines

    typed = d["app_type"] is not None
    comp_rows = [
        f"| {c['component']} | {c.get('id', '')} | {c.get('variant', '')} | {c.get('label', '')} | {', '.join(c['states'])} |"
        + (f" {c['build_with']} |" if typed else "")
        for c in d["components"]
    ]
    state_rows = [
        f"- **{k}**: data keys {', '.join(v) or 'none'}" for k, v in d["state_data"].items()
    ]
    inter = [
        f"- On `{i['control']}`, go to `{i['to']}` (flow: {i['flow']})" for i in d["interactions"]
    ] or ["- None."]
    shots = [f"- {s}" for s in d["screenshots"]] or [
        "- Not generated (run uiw screenshot with the screenshots extra)."
    ]
    t = d["tokens"]
    return "\n".join(
        [
            f"# Handoff: {d['title']} (`{d['screen']}`)",
            "",
            f"UI approved by {d['approval']['by']} at {d['approval']['at']}. Source hash `{d['approval']['hash'][:12]}`.",
            "Generated by uiw handoff. Build exactly this; ask before changing layout, copy or components.",
            "",
            "## Purpose",
            "",
            d["purpose"] or "Not written in notes.md.",
            "",
            f"Intent: {d['intent'] or 'none linked'}",
            "",
            *_app_lines(d),
            f"## Layout ({d['layout_state']} state)",
            "",
            *layout_lines(d["layout"]),
            "",
            "## Components",
            "",
            "| Component | id | Variant | Label | States |" + (" Build it with |" if typed else ""),
            "|---|---|---|---|---|" + ("---|" if typed else ""),
            *comp_rows,
            "",
            "## Tokens",
            "",
            f"- Colors: {', '.join(t['colors'])}",
            f"- Spacing steps: {', '.join(t['spacing']) or 'none'}",
            f"- Font sizes: {', '.join(t['font_sizes']) or 'base'}",
            "- Kit components carry their own token styles in ui/kit/kit.css.",
            *[f"- {BUILD_NAMES[k]}: {v}" for k, v in d["build"].items() if k in BUILD_NAMES],
            *_color_lines(t),
            "",
            "## States",
            "",
            *state_rows,
            "",
            "## Interactions",
            "",
            *inter,
            "",
            "## Accessibility",
            "",
            *[f"- {a}" for a in d["accessibility"]],
            "",
            "## Acceptance checks",
            "",
            *[f"- [ ] {a}" for a in d["acceptance"]],
            "",
            "## Screenshots",
            "",
            *shots,
            "",
        ]
    )


def handoff(project: UiProject, screen: str | None) -> CommandResult:
    """Write handoff files for one screen, or all screens; refuses unless every approval is current."""
    project.require_ui()
    screens = [screen] if screen else project.screen_ids()
    if not screens:
        raise RefusedError("there are no screens to hand off")
    if screen is None:
        states = approval_states(project)
        blocked = [s for s in screens if states[s]["status"] != "current"]
        if blocked:
            detail = ", ".join(f"{s} ({states[s]['status']})" for s in blocked)
            raise RefusedError(
                f"not every screen has a current approval: {detail}; nothing written"
            )
    renderer = Renderer.open(project)
    docs = {s: handoff_data(project, s, renderer) for s in screens}
    written: list[str] = []
    project.handoff_dir.mkdir(parents=True, exist_ok=True)
    for s, data in docs.items():
        md = project.handoff_dir / f"{s}.md"
        js = project.handoff_dir / f"{s}.json"
        md.write_text(_markdown(data), encoding="utf-8")
        js.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written += [project.rel(md), project.rel(js)]
    return CommandResult(
        command="handoff", summary=f"Handoff written for {', '.join(screens)}", written=written
    )
