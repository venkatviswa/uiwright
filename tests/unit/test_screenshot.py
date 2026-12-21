"""uiw screenshot says plainly when Playwright is missing (SHOT-01)."""

import importlib
from pathlib import Path

import pytest

from tests.conftest import write_screen
from uiwright.apps import AppType
from uiwright.errors import RefusedError
from uiwright.init import init_project
from uiwright.project import UiProject
from uiwright.screenshot import take_screenshots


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
        self.sizes: list[tuple[int, int]] = []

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
        self.page.sizes.append((viewport["width"], viewport["height"]))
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


def fake_browser(monkeypatch: pytest.MonkeyPatch) -> _Page:
    """A stand-in for Playwright; a real browser run is a manual check on a Mac."""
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
    return page


def test_one_png_per_state_and_theme(started: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_screen(
        started, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  a: {}\n  b: {}\n"
    )
    page = fake_browser(monkeypatch)
    result = take_screenshots(UiProject(started), width="phone")
    assert result.written == [
        "ui/build/screenshots/home/a-dark.png",
        "ui/build/screenshots/home/a-light.png",
        "ui/build/screenshots/home/b-dark.png",
        "ui/build/screenshots/home/b-light.png",
    ]
    assert page.sizes == [(390, 844)]
    assert page.visits[0].endswith("ui/build/screens/home/a.html")


def test_a_web_screen_is_taken_at_every_breakpoint(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    init_project(workdir, AppType.WEB)
    write_screen(workdir, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  a: {}\n")
    page = fake_browser(monkeypatch)
    result = take_screenshots(UiProject(workdir))
    assert page.sizes == [(1280, 800), (820, 1100), (390, 844)]
    assert "ui/build/screenshots/home/a-tablet-light.png" in result.written
    assert len(result.written) == 6


def test_a_mobile_screen_is_taken_at_its_own_size(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    init_project(workdir, AppType.MOBILE)
    write_screen(workdir, "home", '<main class="p-4">x</main>', "title: H\nstates:\n  a: {}\n")
    page = fake_browser(monkeypatch)
    result = take_screenshots(UiProject(workdir))
    assert page.sizes == [(390, 844)]
    assert result.written[0] == "ui/build/screenshots/home/a-dark.png"
