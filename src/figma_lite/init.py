"""fl init: copy the starter ui/ folder from package data, never overwriting."""

from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path

from figma_lite.errors import RefusedError
from figma_lite.result import CommandResult

KEEP = ".keep"


def _walk(node: Traversable, prefix: str) -> list[tuple[str, Traversable]]:
    out: list[tuple[str, Traversable]] = []
    for child in sorted(node.iterdir(), key=lambda c: c.name):
        rel = f"{prefix}/{child.name}"
        if child.is_dir():
            out += _walk(child, rel)
        elif child.name != "__pycache__" and not child.name.endswith(".pyc"):
            out.append((rel, child))
    return out


def init_project(root: Path) -> CommandResult:
    """Write ui/ with starter tokens, kit, flows and empty folders under root."""
    entries = _walk(files("figma_lite") / "starter" / "ui", "ui")
    clashes = [rel for rel, _ in entries if not rel.endswith(KEEP) and (root / rel).exists()]
    if clashes:
        raise RefusedError(f"would overwrite {', '.join(clashes)}; nothing written")
    written: list[str] = []
    for rel, src in entries:
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if rel.endswith(KEEP):
            continue
        dest.write_bytes(src.read_bytes())
        written.append(rel)
    return CommandResult(
        command="init",
        summary=f"Wrote the starter ui/ folder ({len(written)} files)",
        written=written,
    )
