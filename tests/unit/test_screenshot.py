"""fl screenshot says plainly when Playwright is missing (SHOT-01)."""

import importlib
from pathlib import Path

import pytest

from figma_lite.errors import RefusedError
from figma_lite.project import UiProject
from figma_lite.screenshot import take_screenshots
from tests.conftest import write_screen


def test_missing_playwright_is_explained(started: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_screen(started, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  full: {}\n")
    real = importlib.import_module

    def fake(name: str, package: str | None = None) -> object:
        if name.startswith("playwright"):
            raise ModuleNotFoundError(name)
        return real(name, package)

    monkeypatch.setattr(importlib, "import_module", fake)
    with pytest.raises(RefusedError, match="uv sync --extra screenshots"):
        take_screenshots(UiProject(started))


class _Page:
    def __init__(self) -> None:
        self.visits: list[str] = []

    def goto(self, url: str) -> None:
        self.visits.append(url)

    def evaluate(self, script: str, theme: str) -> None:
        self.visits.append(theme)

    def screenshot(self, path: str, full_page: bool) -> None:
        Path(path).write_bytes(b"\x89PNG fake")


class _Browser:
    def __init__(self, page: _Page) -> None:
        self.page = page

    def new_page(self, viewport: dict[str, int]) -> _Page:
        assert viewport == {"width": 390, "height": 844}
        return self.page

    def close(self) -> None:
        pass


class _Playwright:
    def __init__(self, page: _Page) -> None:
        self.chromium = self
        self.page = page

    def launch(self) -> _Browser:
        return _Browser(self.page)

    def __enter__(self) -> _Playwright:
        return self

    def __exit__(self, *args: object) -> None:
        pass


def test_one_png_per_state_and_theme(started: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Drives a stand-in for Playwright; a real browser run is a manual check on a Mac."""
    write_screen(
        started, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  a: {}\n  b: {}\n"
    )
    page = _Page()

    class FakeModule:
        @staticmethod
        def sync_playwright() -> _Playwright:
            return _Playwright(page)

    real = importlib.import_module
    monkeypatch.setattr(
        importlib,
        "import_module",
        lambda name, package=None: (
            FakeModule if name.startswith("playwright") else real(name, package)
        ),
    )
    result = take_screenshots(UiProject(started), width="phone")
    assert result.written == [
        "ui/build/screenshots/home/a-dark.png",
        "ui/build/screenshots/home/a-light.png",
        "ui/build/screenshots/home/b-dark.png",
        "ui/build/screenshots/home/b-light.png",
    ]
    assert page.visits[0].endswith("ui/build/screens/home/a.html")
