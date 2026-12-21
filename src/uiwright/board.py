"""uiw board: one self-contained review board file (BRD-01, BRD-02, BRD-05, ADR-0004)."""

import json
from dataclasses import asdict
from importlib.resources import files
from typing import Any

from uiwright.apps import APP_LABELS, screen_app, sizes_for
from uiwright.comments import all_comments
from uiwright.flows import load_flows
from uiwright.frames import frame_css
from uiwright.gate import approval_states
from uiwright.kit import KitComponent
from uiwright.lint import check_project
from uiwright.project import UiProject
from uiwright.render import Renderer, load_states, screen_notes
from uiwright.result import CommandResult

PLACEHOLDER = "__UIW_DATA__"


def board_data(project: UiProject) -> dict[str, Any]:
    """Everything the board shows: pages per state, flows, comments, check results, kit."""
    renderer = Renderer.open(project)
    problems = check_project(project).problems
    screens: list[dict[str, Any]] = []
    for screen_id in project.screen_ids():
        states = load_states(project, screen_id)
        pages: dict[str, dict[str, str]] = {}
        for state in states.states:
            _, markup = renderer.framed(screen_id, state)
            pages[state] = {"css": renderer.page_css(markup), "html": markup}
        own = f"ui/screens/{screen_id}/"
        app_type = screen_app(project, screen_id)
        screens.append(
            {
                "id": screen_id,
                "title": states.title,
                "app_type": app_type,
                "sizes": [asdict(size) for size in sizes_for(app_type)],
                "notes": screen_notes(project.screens_dir / screen_id),
                "states": list(states.states),
                "pages": pages,
                "problems": [p.model_dump() for p in problems if p.file.startswith(own)],
            }
        )
    types = {s["app_type"] for s in screens} or {renderer.app.app_type}
    return {
        "project": renderer.app.name or project.root.name,
        "app_labels": APP_LABELS,
        "themes": renderer.tokens.theme_names,
        "css": {
            "base": renderer.base_css(),
            "kit": renderer.kit.css,
            "frames": {t: frame_css(t) for t in types if t},
        },
        "screens": screens,
        "flows": [f.model_dump(exclude_none=True) for f in load_flows(project).flows],
        "flow_problems": [p.model_dump() for p in problems if p.rule == "flow"],
        "comments": all_comments(project),
        "approvals": approval_states(project),
        "kit": [_kit_part(renderer, c) for c in renderer.kit.shown_for(types)],
    }


def _kit_part(renderer: Renderer, component: KitComponent) -> dict[str, Any]:
    """A kit example, with the styles of its app type when it was made for just one."""
    markup = renderer.snippet(component.example)
    if len(component.apps) == 1:
        markup = f'<div class="uiw-app--{component.apps[0]}">{markup}</div>'
    return {
        "name": component.name,
        "usage": component.usage,
        "params": component.params,
        "example": component.example,
        "apps": component.apps,
        "page": {"css": renderer.page_css(markup), "html": markup},
    }


def board_html(project: UiProject) -> str:
    """The board page with its data inlined as JSON that cannot close the script block."""
    data = json.dumps(board_data(project), ensure_ascii=False, separators=(",", ":"))
    safe = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = files("uiwright").joinpath("assets", "board.html").read_text(encoding="utf-8")
    return template.replace(PLACEHOLDER, safe)


def build_board(project: UiProject) -> CommandResult:
    html = board_html(project)
    path = project.build_dir / "board" / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    screens = len(project.screen_ids())
    return CommandResult(
        command="board",
        summary=f"Wrote the review board with {screens} screens; open it in a browser, "
        "or run uiw serve to comment from it",
        written=[project.rel(path)],
    )
