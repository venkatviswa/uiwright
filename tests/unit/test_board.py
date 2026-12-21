"""The review board (BRD-01, BRD-02, AC-03)."""

import json
import re
from pathlib import Path

from tests.conftest import write_screen
from uiwright.board import build_board
from uiwright.comments import add_comment
from uiwright.project import UiProject

STATES = "title: {title}\nstates:\n  empty: {{}}\n  full: {{}}\n"


def make(root: Path) -> UiProject:
    write_screen(
        root,
        "first",
        '<main class="p-4">{{ kit.button("Next", id="next") }}</main>',
        STATES.format(title="First"),
    )
    write_screen(
        root,
        "second",
        '<main class="p-4">{{ kit.badge("Done") }}</main>',
        STATES.format(title="Second"),
    )
    (root / "ui/flows/flows.yaml").write_text(
        "flows:\n  - name: Happy path\n    steps:\n      - {screen: first, control: next, to: second}\n",
        encoding="utf-8",
    )
    return UiProject(root)


def board_data(root: Path) -> dict[str, object]:
    html = (root / "ui/build/board/index.html").read_text(encoding="utf-8")
    match = re.search(
        r'<script type="application/json" id="uiw-data">(.*?)</script>', html, re.DOTALL
    )
    assert match
    data: dict[str, object] = json.loads(match.group(1))
    return data


def test_board_is_one_file_with_every_screen_state_and_flow(started: Path) -> None:
    result = build_board(make(started))
    assert result.written == ["ui/build/board/index.html"]
    data = board_data(started)
    screens = data["screens"]
    assert isinstance(screens, list)
    assert [s["id"] for s in screens] == ["first", "second"]
    assert all(set(s["pages"]) == {"empty", "full"} for s in screens)
    assert data["flows"][0]["name"] == "Happy path"  # type: ignore[index]
    assert data["themes"] == ["dark", "light"]
    assert len(data["kit"]) == 12  # type: ignore[arg-type]


def test_board_loads_nothing_external(started: Path) -> None:
    build_board(make(started))
    html = (started / "ui/build/board/index.html").read_text(encoding="utf-8")
    assert not re.search(r"""(src|href)\s*=\s*["']?(https?:)?//""", html)
    assert "<link" not in html
    assert "@import" not in html
    assert not re.search(r"url\(\s*['\"]?https?:", html)
    assert not re.search(r"<script[^>]+src=", html)


def test_comment_text_cannot_break_out_of_the_data_block(started: Path) -> None:
    project = make(started)
    add_comment(project, "first", "</script><script>alert(1)</script>", author="A")
    build_board(project)
    data = board_data(started)
    comments = data["comments"]
    assert isinstance(comments, dict)
    assert comments["first"][0]["text"] == "</script><script>alert(1)</script>"


def test_board_carries_check_results(started: Path) -> None:
    project = make(started)
    write_screen(
        started, "second", '<main>\n<p style="x">a</p>\n</main>', STATES.format(title="Second")
    )
    build_board(project)
    data = board_data(started)
    screens = data["screens"]
    assert isinstance(screens, list)
    by_id = {s["id"]: s for s in screens}
    assert by_id["first"]["problems"] == []
    assert by_id["second"]["problems"][0]["rule"] == "inline-style"


def test_board_draws_each_screen_in_the_frame_of_its_app_type(started: Path) -> None:
    write_screen(
        started,
        "phone",
        '<main class="p-4">{{ kit.badge("Done") }}</main>',
        "title: Phone\napp_type: mobile\nstates:\n  full: {}\n",
    )
    build_board(make(started))
    data = board_data(started)
    screens = {s["id"]: s for s in data["screens"]}  # type: ignore[attr-defined]
    assert screens["phone"]["app_type"] == "mobile"
    assert screens["phone"]["sizes"] == [{"name": "phone", "width": 390, "height": 844}]
    assert "uiw-app--mobile" in screens["phone"]["pages"]["full"]["html"]
    assert "--uiw-safe-top: 47px" in data["css"]["frames"]["mobile"]  # type: ignore[index]
    assert screens["first"]["app_type"] is None
    assert "uiw-app" not in screens["first"]["pages"]["full"]["html"]
    kit = {k["name"]: k for k in data["kit"]}  # type: ignore[attr-defined]
    assert kit["nav_bar"]["apps"] == ["mobile"]
    assert '<div class="uiw-app--mobile">' in kit["nav_bar"]["page"]["html"]
    assert kit["button"]["apps"] == []


def test_board_is_named_after_the_app(started: Path) -> None:
    (started / "ui/app.yaml").write_text("app_type: web\nname: Orchard\n", encoding="utf-8")
    build_board(make(started))
    assert board_data(started)["project"] == "Orchard"
