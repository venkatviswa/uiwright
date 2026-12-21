"""The offline demo runs end to end in-process, with the socket guard on (DEMO-01, AC-01..05)."""

import json
import re
from pathlib import Path

import pytest
from typer.testing import CliRunner

from tests.scripts_loader import load_script
from uiwright.cli import app

demo_module = load_script("demo")
runner = CliRunner()


def cli_invoke(argv: list[str]) -> tuple[int, str]:
    result = runner.invoke(app, argv)
    return result.exit_code, result.output.strip()


@pytest.fixture(scope="module")
def demo(tmp_path_factory: pytest.TempPathFactory) -> object:
    return demo_module.run(tmp_path_factory.mktemp("demo") / "run", cli_invoke)


def _step(demo: object, title: str) -> object:
    return next(s for s in demo.steps if s.title == title)  # type: ignore[attr-defined]


def test_ends_with_three_approved_screens_and_handoff(demo: object) -> None:
    """AC-01: from the ask to the handoff with no network."""
    project: Path = demo.project  # type: ignore[attr-defined]
    approvals = (project / "ui" / "approvals.yaml").read_text(encoding="utf-8")
    for screen in ("import-file", "map-fields", "load-results"):
        assert screen in approvals
        data = json.loads((project / "ui" / "handoff" / f"{screen}.json").read_text("utf-8"))
        assert data["approval"]["by"] == "Priya (reviewer)"
        assert data["intent"] == "INT-012"
    flow = json.loads((project / "ui/handoff/import-file.json").read_text("utf-8"))
    assert flow["interactions"] == [
        {"flow": "Import a CSV", "control": "next-map", "to": "map-fields"}
    ]
    transcript = (demo.out / "transcript.md").read_text(encoding="utf-8")  # type: ignore[attr-defined]
    assert "$ uiw handoff --root project" in transcript
    assert str(project) not in transcript


def test_first_draft_fails_and_the_fix_passes(demo: object) -> None:
    """AC-02: the recorded v1 draft has a raw color and a raw button; v2 is clean."""
    first = _step(demo, "Check the draft")
    assert first.code == 1  # type: ignore[attr-defined]
    assert "[raw-color] raw color '#2563eb'" in first.output  # type: ignore[attr-defined]
    assert "[raw-tag] raw <button> outside the kit" in first.output  # type: ignore[attr-defined]
    assert _step(demo, "Check again").code == 0  # type: ignore[attr-defined]


def test_review_comment_blocks_approval_until_resolved(demo: object) -> None:
    refused = _step(demo, "Approval is refused while a comment is open")
    assert refused.code == 3  # type: ignore[attr-defined]
    assert "1 open comment (c1)" in refused.output  # type: ignore[attr-defined]


def test_board_loads_nothing_external(demo: object) -> None:
    """AC-03 on the demo's own board."""
    board = (demo.project / "ui/build/board/index.html").read_text("utf-8")  # type: ignore[attr-defined]
    assert not re.search(r"""(?:src|href)\s*=\s*["']?(?:https?:)?//""", board)
    assert not re.search(r"url\(\s*['\"]?(?:https?:)?//", board)
    assert "@import" not in board
    assert "UI approved" in board


def test_contrast_passes_in_both_themes(demo: object) -> None:
    """AC-05: uiw check covers 4.5:1 in light and dark."""
    assert "checked in dark and light" in _step(demo, "Check the revision").output  # type: ignore[attr-defined]


def test_token_change_after_approval_makes_handoff_refuse(demo: object) -> None:
    """AC-04 on the demo project: edit a token, the approval goes stale, handoff exits 3."""
    project: Path = demo.project  # type: ignore[attr-defined]
    light = project / "ui/tokens/themes/light.json"
    light.write_text(
        light.read_text("utf-8").replace("{color.blue.600}", "{color.blue.700}", 1), "utf-8"
    )
    code, output = cli_invoke(["handoff", "--root", str(project)])
    assert code == 3
    assert "stale" in output
