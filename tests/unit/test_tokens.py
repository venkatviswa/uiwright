"""W3C token loading and alias resolution (TOK-01)."""

import json
from pathlib import Path

import pytest

from figma_lite.errors import RefusedError
from figma_lite.project import UiProject
from figma_lite.tokens import load_tokens


def _write(path: Path, doc: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc), encoding="utf-8")


def test_starter_tokens_resolve_in_both_themes(started: Path) -> None:
    tokens = load_tokens(UiProject(started))
    assert tokens.theme_names == ["dark", "light"]
    assert tokens.semantic_color("light", "surface") == "#ffffff"
    assert tokens.semantic_color("dark", "surface") == "#141a24"
    assert tokens.spacing == {"0": 0, "1": 4, "2": 8, "3": 12, "4": 16, "6": 24, "8": 32, "12": 48}
    assert tokens.font_sizes["base"] == 16
    assert "accent" in tokens.semantic_names


def test_alias_chain_resolves(started: Path) -> None:
    theme = started / "ui/tokens/themes/light.json"
    doc = json.loads(theme.read_text(encoding="utf-8"))
    doc["color"]["brand"] = {"$value": "{color.accent}"}
    _write(theme, doc)
    tokens = load_tokens(UiProject(started))
    assert tokens.semantic_color("light", "brand") == tokens.semantic_color("light", "accent")


def test_unknown_alias_is_refused_with_path(started: Path) -> None:
    theme = started / "ui/tokens/themes/light.json"
    doc = json.loads(theme.read_text(encoding="utf-8"))
    doc["color"]["fg"] = {"$value": "{color.nope.500}"}
    _write(theme, doc)
    with pytest.raises(RefusedError, match=r"color\.fg.*color\.nope\.500"):
        load_tokens(UiProject(started))


def test_alias_cycle_is_refused(started: Path) -> None:
    theme = started / "ui/tokens/themes/dark.json"
    doc = json.loads(theme.read_text(encoding="utf-8"))
    doc["color"]["a"] = {"$value": "{color.b}"}
    doc["color"]["b"] = {"$value": "{color.a}"}
    _write(theme, doc)
    with pytest.raises(RefusedError, match="cycle"):
        load_tokens(UiProject(started))


def test_color_without_hex_or_srgb_is_refused(started: Path) -> None:
    base = started / "ui/tokens/tokens.json"
    doc = json.loads(base.read_text(encoding="utf-8"))
    doc["color"]["blue"]["600"] = {"$value": {"colorSpace": "lab", "components": [1, 2, 3]}}
    _write(base, doc)
    with pytest.raises(RefusedError, match=r"color\.blue\.600"):
        load_tokens(UiProject(started))


def test_srgb_components_and_plain_hex_both_load(started: Path) -> None:
    base = started / "ui/tokens/tokens.json"
    doc = json.loads(base.read_text(encoding="utf-8"))
    doc["color"]["blue"]["600"] = {"$value": {"colorSpace": "srgb", "components": [1, 0, 0]}}
    doc["color"]["blue"]["700"] = {"$value": "#00FF00"}
    _write(base, doc)
    tokens = load_tokens(UiProject(started))
    assert tokens.semantic_color("light", "accent") == "#ff0000"
    assert tokens.semantic_color("light", "accent-hover") == "#00ff00"


def test_missing_ui_folder_is_refused(workdir: Path) -> None:
    with pytest.raises(RefusedError, match="fl init"):
        load_tokens(UiProject(workdir))


def test_invalid_json_is_refused(started: Path) -> None:
    (started / "ui/tokens/tokens.json").write_text("{nope", encoding="utf-8")
    with pytest.raises(RefusedError, match=r"tokens\.json"):
        load_tokens(UiProject(started))
