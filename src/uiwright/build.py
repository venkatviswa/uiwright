"""uiw build: token outputs (and, from INT-003, rendered screens) in one pass."""

import json
from dataclasses import asdict
from pathlib import Path

from uiwright import __version__
from uiwright.apps import screen_app, sizes_for
from uiwright.outputs import python_constants, qss, tailwind_theme, tokens_css, utilities_css
from uiwright.project import UiProject
from uiwright.render import COMPONENT_ATTR, Renderer, load_states, screen_notes
from uiwright.result import CommandResult
from uiwright.tokens import Tokens, load_tokens


def _write(project: UiProject, path: Path, text: str, written: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    written.append(project.rel(path))


def write_token_outputs(project: UiProject, tokens: Tokens) -> list[str]:
    out = project.build_dir
    written: list[str] = []
    _write(project, out / "tokens.css", tokens_css(tokens), written)
    _write(project, out / "utilities.css", utilities_css(tokens), written)
    _write(project, out / "tailwind.theme.js", tailwind_theme(tokens), written)
    for theme in tokens.theme_names:
        _write(project, out / f"theme-{theme}.qss", qss(tokens, theme), written)
    _write(project, out / "tokens.py", python_constants(tokens), written)
    return written


def build_tokens(project: UiProject) -> CommandResult:
    """Load the tokens (refusing bad ones before writing anything) and write every output."""
    tokens = load_tokens(project)
    written = write_token_outputs(project, tokens)
    return CommandResult(
        command="build",
        summary=f"Built tokens: {len(tokens.semantic_names)} semantic colors, "
        f"{len(tokens.theme_names)} themes",
        written=written,
    )


def build_all(project: UiProject) -> CommandResult:
    """Token outputs, kit CSS, every screen in every state, and a manifest for the board."""
    renderer = Renderer.open(project)
    written = write_token_outputs(project, renderer.tokens)
    _write(project, project.build_dir / "kit.css", renderer.kit.css, written)
    screens: list[dict[str, object]] = []
    total = 0
    for screen_id in project.screen_ids():
        used: set[str] = set()
        state_names: list[str] = []
        states = load_states(project, screen_id)
        for state in states.states:
            page = renderer.page(screen_id, state)
            used |= set(COMPONENT_ATTR.findall(page))
            _write(
                project, project.build_dir / "screens" / screen_id / f"{state}.html", page, written
            )
            state_names.append(state)
            total += 1
        app_type = screen_app(project, screen_id)
        screens.append(
            {
                "id": screen_id,
                "title": states.title,
                "app_type": app_type,
                "sizes": [asdict(size) for size in sizes_for(app_type)],
                "states": state_names,
                "notes": screen_notes(project.screens_dir / screen_id),
                "components": sorted(used),
            }
        )
    manifest = {
        "generated_by": f"uiw {__version__}",
        "themes": renderer.tokens.theme_names,
        "kit": renderer.kit.names,
        "screens": screens,
    }
    _write(
        project, project.build_dir / "manifest.json", json.dumps(manifest, indent=2) + "\n", written
    )
    return CommandResult(
        command="build",
        summary=f"Built tokens, {len(screens)} screens and {total} screen states",
        written=written,
        data={"screens": len(screens), "states": total},
    )
