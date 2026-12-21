"""uiw init: copy the starter ui/ folder from package data, never overwriting."""

from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path

from uiwright.apps import APP_LABELS, AppType
from uiwright.errors import RefusedError
from uiwright.project import UiProject, dump_yaml
from uiwright.result import CommandResult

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


def init_project(root: Path, app_type: AppType | None = None, name: str = "") -> CommandResult:
    """Write ui/ with starter tokens, kit, flows and empty folders, and the app type if given."""
    app_file = UiProject(root).app_file
    entries = _walk(files("uiwright") / "starter" / "ui", "ui")
    clashes = [rel for rel, _ in entries if not rel.endswith(KEEP) and (root / rel).exists()]
    if app_file.exists():
        clashes.append("ui/app.yaml")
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
    if app_type:
        dump_yaml(app_file, {"app_type": app_type.value, "name": name or root.name})
        written.append("ui/app.yaml")
        note = f"{APP_LABELS[app_type]}; a screen can set its own app_type in states.yaml"
    else:
        note = "no app type set; pass --app desktop, web or mobile to draw one"
    return CommandResult(
        command="init",
        summary=f"Wrote the starter ui/ folder ({len(written)} files): {note}",
        written=written,
    )
