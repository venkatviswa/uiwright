"""fl build: token outputs (and, from INT-003, rendered screens) in one pass."""

import json
from pathlib import Path

from figma_lite import __version__
from figma_lite.outputs import python_constants, qss, tailwind_theme, tokens_css, utilities_css
from figma_lite.project import UiProject
from figma_lite.render import COMPONENT_ATTR, Renderer, load_states, screen_notes
from figma_lite.result import CommandResult
from figma_lite.tokens import Tokens, load_tokens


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
        screens.append(
            {
                "id": screen_id,
                "title": states.title,
                "states": state_names,
                "notes": screen_notes(project.screens_dir / screen_id),
                "components": sorted(used),
            }
        )
    manifest = {
        "generated_by": f"fl {__version__}",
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
