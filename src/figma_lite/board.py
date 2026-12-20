"""fl board: one self-contained review board file (BRD-01, BRD-02, ADR-0004)."""

import json
from importlib.resources import files
from typing import Any

from figma_lite.comments import all_comments
from figma_lite.flows import load_flows
from figma_lite.gate import approval_states
from figma_lite.lint import check_project
from figma_lite.project import UiProject
from figma_lite.render import Renderer, load_states, screen_notes
from figma_lite.result import CommandResult

PLACEHOLDER = "__FL_DATA__"


def board_data(project: UiProject) -> dict[str, Any]:
    """Everything the board shows: pages per state, flows, comments, check results, kit."""
    renderer = Renderer.open(project)
    problems = check_project(project).problems
    screens: list[dict[str, Any]] = []
    for screen_id in project.screen_ids():
        states = load_states(project, screen_id)
        pages: dict[str, dict[str, str]] = {}
        for state in states.states:
            _, markup = renderer.body(screen_id, state)
            pages[state] = {"css": renderer.page_css(markup), "html": markup}
        own = f"ui/screens/{screen_id}/"
        screens.append(
            {
                "id": screen_id,
                "title": states.title,
                "notes": screen_notes(project.screens_dir / screen_id),
                "states": list(states.states),
                "pages": pages,
                "problems": [p.model_dump() for p in problems if p.file.startswith(own)],
            }
        )
    kit = []
    for component in renderer.kit.components:
        markup = renderer.snippet(component.example)
        kit.append(
            {
                "name": component.name,
                "usage": component.usage,
                "params": component.params,
                "example": component.example,
                "page": {"css": renderer.page_css(markup), "html": markup},
            }
        )
    return {
        "project": project.root.name,
        "themes": renderer.tokens.theme_names,
        "css": {"base": renderer.base_css(), "kit": renderer.kit.css},
        "screens": screens,
        "flows": [f.model_dump(exclude_none=True) for f in load_flows(project).flows],
        "flow_problems": [p.model_dump() for p in problems if p.rule == "flow"],
        "comments": all_comments(project),
        "approvals": approval_states(project),
        "kit": kit,
    }


def board_html(project: UiProject) -> str:
    """The board page with its data inlined as JSON that cannot close the script block."""
    data = json.dumps(board_data(project), ensure_ascii=False, separators=(",", ":"))
    safe = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = files("figma_lite").joinpath("assets", "board.html").read_text(encoding="utf-8")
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
        "or run fl serve to comment from it",
        written=[project.rel(path)],
    )
