"""uiw screenshot: PNGs of each screen, state and theme with Playwright, when installed (SHOT-01)."""

import importlib
from collections import defaultdict
from pathlib import Path
from typing import Any

from uiwright.apps import UNTYPED_SIZES, AppType, Size, screen_app, sizes_for
from uiwright.build import build_all
from uiwright.errors import RefusedError
from uiwright.project import UiProject
from uiwright.render import load_states
from uiwright.result import CommandResult
from uiwright.tokens import load_tokens

INSTALL = "uv sync --extra screenshots && uv run playwright install chromium"
WIDTHS = {size.name: size for size in UNTYPED_SIZES}  # what --width picks, with no app type


def _playwright() -> Any:
    try:
        return importlib.import_module("playwright.sync_api")
    except ModuleNotFoundError as error:
        raise RefusedError(
            f"screenshots need the optional Playwright extra and its browser: run {INSTALL}"
        ) from error


def screenshot_paths(
    project: UiProject,
    screen: str,
    states: list[str],
    themes: list[str],
    app_type: AppType | None,
) -> list[tuple[Size | None, list[Path]]]:
    """Every picture of a screen, grouped by size. The size is in the name only when it varies."""
    folder = project.build_dir / "screenshots" / screen
    sizes = sizes_for(app_type) if app_type else (None,)
    return [
        (
            size,
            [
                folder / f"{state}{f'-{size.name}' if size and len(sizes) > 1 else ''}-{theme}.png"
                for state in states
                for theme in themes
            ],
        )
        for size in sizes
    ]


def take_screenshots(
    project: UiProject, screen: str | None = None, width: str = "desktop"
) -> CommandResult:
    """Build, then open each rendered page in headless Chromium and save one PNG per theme.

    A screen with an app type is taken at that type's sizes; ``width`` is for screens without one.
    """
    sync_api = _playwright()
    build_all(project)
    themes = load_tokens(project).theme_names
    screens = [screen] if screen else project.screen_ids()
    shots: dict[Size, list[tuple[str, str, str, Path]]] = defaultdict(list)
    for screen_id in screens:
        states = list(load_states(project, screen_id).states)
        named = [(state, theme) for state in states for theme in themes]
        for size, paths in screenshot_paths(
            project, screen_id, states, themes, screen_app(project, screen_id)
        ):
            shots[size or WIDTHS[width]] += [
                (screen_id, state, theme, out)
                for (state, theme), out in zip(named, paths, strict=True)
            ]
    written: list[str] = []
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as error:
            raise RefusedError(f"could not start Chromium ({error}); run {INSTALL}") from error
        for size, pictures in shots.items():
            page = browser.new_page(viewport={"width": size.width, "height": size.height})
            for screen_id, state, theme, out in pictures:
                source = project.build_dir / "screens" / screen_id / f"{state}.html"
                page.goto(source.resolve().as_uri())
                page.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
                out.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(out), full_page=True)
                written.append(project.rel(out))
        browser.close()
    return CommandResult(
        command="screenshot", summary=f"Saved {len(written)} screenshots", written=written
    )
