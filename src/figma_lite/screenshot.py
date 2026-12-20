"""fl screenshot: PNGs of each screen, state and theme with Playwright, when installed (SHOT-01)."""

import importlib
from typing import Any

from figma_lite.build import build_all
from figma_lite.errors import RefusedError
from figma_lite.project import UiProject
from figma_lite.render import load_states
from figma_lite.result import CommandResult
from figma_lite.tokens import load_tokens

INSTALL = "uv sync --extra screenshots && uv run playwright install chromium"
SIZES = {"desktop": (1280, 800), "phone": (390, 844)}


def _playwright() -> Any:
    try:
        return importlib.import_module("playwright.sync_api")
    except ModuleNotFoundError as error:
        raise RefusedError(
            f"screenshots need the optional Playwright extra and its browser: run {INSTALL}"
        ) from error


def take_screenshots(
    project: UiProject, screen: str | None = None, width: str = "desktop"
) -> CommandResult:
    """Build, then open each rendered page in headless Chromium and save one PNG per theme."""
    sync_api = _playwright()
    build_all(project)
    themes = load_tokens(project).theme_names
    screens = [screen] if screen else project.screen_ids()
    w, h = SIZES[width]
    written: list[str] = []
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as error:
            raise RefusedError(f"could not start Chromium ({error}); run {INSTALL}") from error
        page = browser.new_page(viewport={"width": w, "height": h})
        for screen_id in screens:
            for state in load_states(project, screen_id).states:
                source = project.build_dir / "screens" / screen_id / f"{state}.html"
                page.goto(source.resolve().as_uri())
                for theme in themes:
                    page.evaluate(
                        "t => document.documentElement.setAttribute('data-theme', t)", theme
                    )
                    out = project.build_dir / "screenshots" / screen_id / f"{state}-{theme}.png"
                    out.parent.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(out), full_page=True)
                    written.append(project.rel(out))
        browser.close()
    return CommandResult(
        command="screenshot", summary=f"Saved {len(written)} screenshots", written=written
    )
