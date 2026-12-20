"""W3C Design Tokens (2025.10): load base and theme files, resolve aliases, normalise values."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from figma_lite.errors import RefusedError
from figma_lite.project import UiProject

ALIAS = re.compile(r"^\{([A-Za-z0-9_.\-]+)\}$")
HEX = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
REM_PX = 16


@dataclass(frozen=True)
class RawToken:
    path: str
    type: str
    value: Any


@dataclass
class Tokens:
    """Resolved tokens. Colors are lower-case #rrggbb; dimensions are px numbers."""

    palette: dict[str, str] = field(default_factory=dict)
    spacing: dict[str, float] = field(default_factory=dict)
    radius: dict[str, float] = field(default_factory=dict)
    font_sizes: dict[str, float] = field(default_factory=dict)
    font_weights: dict[str, int] = field(default_factory=dict)
    font_families: dict[str, list[str]] = field(default_factory=dict)
    themes: dict[str, dict[str, str]] = field(default_factory=dict)
    theme_refs: dict[str, dict[str, str]] = field(default_factory=dict)

    @property
    def theme_names(self) -> list[str]:
        return sorted(self.themes)

    @property
    def semantic_names(self) -> list[str]:
        names: set[str] = set()
        for colors in self.themes.values():
            names |= set(colors)
        return sorted(names)

    def semantic_color(self, theme: str, name: str) -> str:
        return self.themes[theme][name]


def _read_json(path: Path, root: Path) -> dict[str, Any]:
    rel = path.relative_to(root).as_posix()
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RefusedError(f"{rel} is not readable JSON: {error}") from error
    if not isinstance(doc, dict):
        raise RefusedError(f"{rel} must hold a JSON object")
    return doc


def flatten(node: dict[str, Any], prefix: str = "", inherited: str = "") -> dict[str, RawToken]:
    """Walk a W3C token tree into {dotted.path: RawToken}, inheriting $type from groups."""
    out: dict[str, RawToken] = {}
    group_type = str(node.get("$type", inherited))
    for key, child in node.items():
        if key.startswith("$") or not isinstance(child, dict):
            continue
        path = f"{prefix}.{key}" if prefix else key
        if "$value" in child:
            out[path] = RawToken(path, str(child.get("$type", group_type)), child["$value"])
        else:
            out |= flatten(child, path, group_type)
    return out


def resolve(path: str, table: dict[str, RawToken], seen: tuple[str, ...] = ()) -> RawToken:
    """Follow {alias} references to a concrete token, refusing unknown targets and cycles."""
    token = table[path]
    match = ALIAS.match(token.value) if isinstance(token.value, str) else None
    if not match:
        return token
    target = match.group(1)
    if target in seen or target == path:
        chain = " -> ".join((*seen, path, target))
        raise RefusedError(f"alias cycle in tokens: {chain}")
    if target not in table:
        origin = seen[0] if seen else path
        raise RefusedError(f"token {origin}: unknown alias {{{target}}}")
    found = resolve(target, table, (*seen, path))
    return RawToken(path, token.type or found.type, found.value)


def to_hex(token: RawToken) -> str:
    """A W3C color value (object or hex string) as #rrggbb."""
    value = token.value
    if isinstance(value, str) and HEX.match(value):
        hexpart = value[1:].lower()
        if len(hexpart) == 3:
            hexpart = "".join(ch * 2 for ch in hexpart)
        return f"#{hexpart}"
    if isinstance(value, dict):
        hex_value = value.get("hex")
        if isinstance(hex_value, str) and HEX.match(hex_value):
            return to_hex(RawToken(token.path, token.type, hex_value))
        comps = value.get("components")
        if value.get("colorSpace") == "srgb" and isinstance(comps, list) and len(comps) == 3:
            return "#" + "".join(f"{round(float(c) * 255):02x}" for c in comps)
    raise RefusedError(f"token {token.path}: color needs a hex value or srgb components")


def to_px(token: RawToken) -> float:
    value = token.value
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, dict) and isinstance(value.get("value"), int | float):
        unit = value.get("unit", "px")
        if unit == "px":
            return float(value["value"])
        if unit == "rem":
            return float(value["value"]) * REM_PX
    raise RefusedError(f"token {token.path}: dimension needs {{value, unit: px|rem}}")


def _group(table: dict[str, RawToken], prefix: str) -> dict[str, RawToken]:
    return {
        path.removeprefix(prefix): resolve(path, table)
        for path in table
        if path.startswith(prefix) and "." not in path.removeprefix(prefix)
    }


def load_tokens(project: UiProject) -> Tokens:
    """Load ui/tokens/tokens.json and ui/tokens/themes/*.json into resolved Tokens."""
    project.require_ui()
    base = flatten(_read_json(project.tokens_dir / "tokens.json", project.root))
    tokens = Tokens()
    for path in base:
        token = resolve(path, base)
        if token.type == "color":
            tokens.palette[path] = to_hex(token)
    tokens.spacing = {k: to_px(t) for k, t in _group(base, "space.").items()}
    tokens.radius = {k: to_px(t) for k, t in _group(base, "radius.").items()}
    tokens.font_sizes = {k: to_px(t) for k, t in _group(base, "font.size.").items()}
    tokens.font_weights = {k: int(t.value) for k, t in _group(base, "font.weight.").items()}
    tokens.font_families = {
        k: [str(f) for f in t.value] if isinstance(t.value, list) else [str(t.value)]
        for k, t in _group(base, "font.family.").items()
    }
    themes_dir = project.tokens_dir / "themes"
    theme_files = sorted(themes_dir.glob("*.json")) if themes_dir.is_dir() else []
    if not theme_files:
        raise RefusedError("ui/tokens/themes/ has no theme files (light.json, dark.json)")
    for theme_file in theme_files:
        theme = flatten(_read_json(theme_file, project.root))
        table = base | theme
        colors: dict[str, str] = {}
        refs: dict[str, str] = {}
        for path, raw in theme.items():
            if not path.startswith("color."):
                continue
            name = path.removeprefix("color.")
            colors[name] = to_hex(resolve(path, table))
            match = ALIAS.match(raw.value) if isinstance(raw.value, str) else None
            refs[name] = match.group(1) if match else ""
        tokens.themes[theme_file.stem] = colors
        tokens.theme_refs[theme_file.stem] = refs
    return tokens
