"""Render one screen in one state to a standalone HTML page (SCR-01, SCR-02)."""

import html
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jinja2.sandbox import ImmutableSandboxedEnvironment
from pydantic import BaseModel, ConfigDict

from uiwright.apps import AppConfig, AppType, load_app, screen_app
from uiwright.errors import RefusedError
from uiwright.frames import frame_css, frame_html
from uiwright.kit import Kit, load_kit, make_env, render_source, render_template
from uiwright.outputs import BASE_CSS, tokens_css, utilities_for
from uiwright.project import UiProject, load_yaml
from uiwright.tokens import Tokens, load_tokens

CLASS_ATTR = re.compile(r'class="([^"]*)"')
COMPONENT_ATTR = re.compile(r'data-uiw-component="([a-z_]+)"')
DEFAULT_THEME = "light"


class ScreenStates(BaseModel):
    """states.yaml: a title and synthetic data per state."""

    model_config = ConfigDict(extra="forbid")
    title: str
    app_type: AppType | None = None
    states: dict[str, dict[str, Any]]


def load_states(project: UiProject, screen_id: str) -> ScreenStates:
    folder = project.require_screen(screen_id)
    path = folder / "states.yaml"
    if not path.is_file():
        raise RefusedError(f"{project.rel(path)} is missing; every screen needs its states")
    states = load_yaml(path, ScreenStates, root=project.root)
    if not states.states:
        raise RefusedError(f"{project.rel(path)} lists no states")
    return states


def classes_in(markup: str) -> set[str]:
    return {c for value in CLASS_ATTR.findall(markup) for c in value.split()}


@dataclass
class Renderer:
    """Loads tokens and kit once, then renders any number of screen states."""

    project: UiProject
    tokens: Tokens
    kit: Kit
    env: ImmutableSandboxedEnvironment
    app: AppConfig

    @classmethod
    def open(cls, project: UiProject) -> Renderer:
        tokens = load_tokens(project)
        kit = load_kit(project)
        return cls(project, tokens, kit, make_env(project, kit), load_app(project))

    def body(self, screen_id: str, state: str) -> tuple[ScreenStates, str]:
        states = load_states(self.project, screen_id)
        if state not in states.states:
            known = ", ".join(states.states)
            raise RefusedError(f"screen {screen_id} has no state {state!r} (states: {known})")
        context = {**states.states[state], "state": state, "screen": screen_id}
        markup = render_template(
            self.project, self.env, f"screens/{screen_id}/screen.html", context
        )
        return states, markup

    def framed(self, screen_id: str, state: str) -> tuple[ScreenStates, str]:
        """The screen inside the frame of its app type; the bare markup when it has none."""
        states, markup = self.body(screen_id, state)
        app_type = states.app_type or self.app.app_type
        return states, frame_html(app_type, self.app.name, screen_id, states.title, markup)

    def base_css(self) -> str:
        """Token variables and base styles: the same for every page."""
        return tokens_css(self.tokens) + BASE_CSS

    def page_css(self, markup: str) -> str:
        """Only the utility classes this markup uses."""
        return utilities_for(self.tokens, classes_in(markup))

    def snippet(self, source: str) -> str:
        """Render a template string with the kit (kit examples for the board)."""
        return render_source(self.project, self.env, source)

    def page(self, screen_id: str, state: str, theme: str = DEFAULT_THEME) -> str:
        states, markup = self.framed(screen_id, state)
        app_type = screen_app(self.project, screen_id)
        css = self.base_css() + self.page_css(markup) + self.kit.css + frame_css(app_type)
        title = html.escape(f"{states.title} · {state}")
        return (
            "<!doctype html>\n"
            f'<html lang="en" data-theme="{html.escape(theme)}">\n<head>\n'
            '<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<meta name="uiw-screen" content="{screen_id}">\n'
            f'<meta name="uiw-state" content="{html.escape(state)}">\n'
            f"<title>{title}</title>\n<style>\n{css}</style>\n</head>\n<body>\n"
            f'<div data-uiw-screen="{screen_id}" data-uiw-state="{html.escape(state)}">\n'
            f"{markup.strip()}\n</div>\n</body>\n</html>\n"
        )


def render_screen(
    project: UiProject, screen_id: str, state: str, theme: str = DEFAULT_THEME
) -> str:
    """One standalone page: tokens, used utilities and kit CSS inlined; no links or scripts."""
    return Renderer.open(project).page(screen_id, state, theme)


def screen_notes(folder: Path) -> str:
    notes = folder / "notes.md"
    if not notes.is_file():
        return ""
    paragraphs = [p.strip() for p in notes.read_text(encoding="utf-8").split("\n\n")]
    return next((p for p in paragraphs if p and not p.startswith("#")), "")
