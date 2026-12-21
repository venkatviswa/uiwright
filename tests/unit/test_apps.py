"""App type as an input: desktop, web or mobile, per project and per screen (APP-01 to APP-03)."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from tests.conftest import write_screen
from uiwright.apps import AppType, load_app, screen_app, sizes_for
from uiwright.build import build_all
from uiwright.cli import app
from uiwright.errors import RefusedError
from uiwright.gate import source_hash
from uiwright.init import init_project
from uiwright.project import UiProject
from uiwright.render import Renderer, render_screen

STATES = "title: Home\nstates:\n  full: {}\n"
BODY = '<main class="p-4"><h1 class="text-lg">Hello</h1></main>\n'
runner = CliRunner()


def typed(root: Path, app_type: str) -> UiProject:
    init_project(root, AppType(app_type), "DataLoader++")
    write_screen(root, "home", BODY, STATES)
    return UiProject(root)


@pytest.mark.parametrize("app_type", ["desktop", "web", "mobile"])
def test_init_records_the_app_type(workdir: Path, app_type: str) -> None:
    result = runner.invoke(app, ["init", "--app", app_type, "--name", "DataLoader++"])
    assert result.exit_code == 0, result.output
    assert "ui/app.yaml" in result.output
    config = load_app(UiProject(workdir))
    assert config.app_type == app_type
    assert config.name == "DataLoader++"


def test_init_without_a_type_writes_no_app_file_and_says_how(workdir: Path) -> None:
    result = runner.invoke(app, ["init"])
    assert result.exit_code == 0
    assert not (workdir / "ui/app.yaml").exists()
    assert "--app" in result.output
    assert load_app(UiProject(workdir)).app_type is None


def test_unknown_type_is_a_usage_error_with_nothing_written(workdir: Path) -> None:
    result = runner.invoke(app, ["init", "--app", "watch"])
    assert result.exit_code == 2
    assert not (workdir / "ui").exists()


def test_init_refuses_over_an_existing_app_file(workdir: Path) -> None:
    (workdir / "ui").mkdir()
    (workdir / "ui/app.yaml").write_text("app_type: web\n", encoding="utf-8")
    with pytest.raises(RefusedError, match=r"ui/app\.yaml"):
        init_project(workdir, AppType.MOBILE)
    assert (workdir / "ui/app.yaml").read_text("utf-8") == "app_type: web\n"
    assert not (workdir / "ui/kit").exists()


def test_bad_app_file_is_refused_by_name(started: Path) -> None:
    (started / "ui/app.yaml").write_text("app_type: watch\n", encoding="utf-8")
    with pytest.raises(RefusedError, match=r"ui/app\.yaml: app_type"):
        load_app(UiProject(started))


def test_a_screen_can_override_the_project(workdir: Path) -> None:
    project = typed(workdir, "web")
    write_screen(workdir, "phone", BODY, "app_type: mobile\n" + STATES)
    assert screen_app(project, "home") is AppType.WEB
    assert screen_app(project, "phone") is AppType.MOBILE
    assert "uiw-app--mobile" in render_screen(project, "phone", "full")
    assert "uiw-app--web" in render_screen(project, "home", "full")


def test_sizes_per_type() -> None:
    def shape(app_type: AppType | None) -> list[tuple[str, int, int]]:
        return [(s.name, s.width, s.height) for s in sizes_for(app_type)]

    assert shape(AppType.DESKTOP) == [("window", 1280, 800)]
    assert [(n, w) for n, w, _ in shape(AppType.WEB)] == [
        ("laptop", 1280),
        ("tablet", 820),
        ("phone", 390),
    ]
    assert shape(AppType.MOBILE) == [("phone", 390, 844)]
    assert shape(None) == [("desktop", 1280, 800), ("phone", 390, 844)]


def test_desktop_frame_is_a_window_with_the_app_name(workdir: Path) -> None:
    page = render_screen(typed(workdir, "desktop"), "home", "full")
    assert 'class="uiw-app uiw-app--desktop"' in page
    assert "uiw-window-bar" in page
    assert "DataLoader++" in page


def test_web_frame_is_a_browser_bar(workdir: Path) -> None:
    page = render_screen(typed(workdir, "web"), "home", "full")
    assert "uiw-browser-bar" in page
    assert "dataloader.example/home" in page


def test_mobile_frame_has_both_safe_areas(workdir: Path) -> None:
    page = render_screen(typed(workdir, "mobile"), "home", "full")
    assert "uiw-phone-status" in page
    assert "uiw-phone-home" in page
    assert "--uiw-safe-top: 47px" in page
    assert "--uiw-safe-bottom: 34px" in page


def test_the_frame_is_hidden_from_assistive_tech_and_escapes_the_name(workdir: Path) -> None:
    init_project(workdir, AppType.DESKTOP, "<b>App</b>")
    write_screen(workdir, "home", BODY, STATES)
    page = render_screen(UiProject(workdir), "home", "full")
    assert "<b>App</b>" not in page
    assert 'class="uiw-window-bar" aria-hidden="true"' in page


def test_no_type_means_the_bare_page(started: Path) -> None:
    write_screen(started, "home", BODY, STATES)
    page = render_screen(UiProject(started), "home", "full")
    assert "uiw-app" not in page.split("<body>")[1]
    assert "uiw-window-bar" not in page


def test_breakpoint_classes_become_media_rules_in_order(workdir: Path) -> None:
    project = typed(workdir, "web")
    write_screen(
        workdir,
        "home",
        '<main class="grid grid-cols-1 lg:grid-cols-3 md:grid-cols-2 md:p-8">x</main>',
        STATES,
    )
    page = render_screen(project, "home", "full")
    base = page.index(".grid-cols-1 {")
    medium = page.index("@media (min-width: 768px) { .md\\:grid-cols-2 {")
    large = page.index("@media (min-width: 1024px) { .lg\\:grid-cols-3 {")
    assert base < medium < large
    assert ".md\\:p-8 { padding: var(--uiw-space-8); }" in page
    build_all(project)
    css = (workdir / "ui/build/utilities.css").read_text("utf-8")
    assert ".md\\:flex-row {" in css
    assert ".lg\\:hidden {" in css


def test_build_manifest_names_each_screens_type_and_sizes(workdir: Path) -> None:
    import json

    build_all(typed(workdir, "web"))
    manifest = json.loads((workdir / "ui/build/manifest.json").read_text("utf-8"))
    assert manifest["screens"][0]["app_type"] == "web"
    assert [s["name"] for s in manifest["screens"][0]["sizes"]] == ["laptop", "tablet", "phone"]


def test_app_type_is_part_of_the_approval_hash_only_when_set(started: Path) -> None:
    write_screen(started, "home", BODY, STATES)
    project = UiProject(started)
    before = source_hash(project, "home")
    (started / "ui/app.yaml").write_text("app_type: web\n", encoding="utf-8")
    assert source_hash(project, "home") != before
    (started / "ui/app.yaml").unlink()
    assert source_hash(project, "home") == before


def test_framed_and_plain_markup_are_both_available(workdir: Path) -> None:
    renderer = Renderer.open(typed(workdir, "mobile"))
    _, plain = renderer.body("home", "full")
    _, framed = renderer.framed("home", "full")
    assert "uiw-phone-status" not in plain
    assert plain.strip() in framed
