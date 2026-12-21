"""Where things live in a project's ui/ folder, and safe loading of its YAML files."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ValidationError

from uiwright.errors import RefusedError

SCREEN_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")


@dataclass(frozen=True)
class UiProject:
    """A project folder that holds (or will hold) ui/."""

    root: Path

    @property
    def ui(self) -> Path:
        return self.root / "ui"

    @property
    def tokens_dir(self) -> Path:
        return self.ui / "tokens"

    @property
    def kit_dir(self) -> Path:
        return self.ui / "kit"

    @property
    def screens_dir(self) -> Path:
        return self.ui / "screens"

    @property
    def flows_file(self) -> Path:
        return self.ui / "flows" / "flows.yaml"

    @property
    def app_file(self) -> Path:
        return self.ui / "app.yaml"

    @property
    def comments_dir(self) -> Path:
        return self.ui / "comments"

    @property
    def approvals_file(self) -> Path:
        return self.ui / "approvals.yaml"

    @property
    def build_dir(self) -> Path:
        return self.ui / "build"

    @property
    def handoff_dir(self) -> Path:
        return self.ui / "handoff"

    def rel(self, path: Path) -> str:
        """Path relative to the project root, with forward slashes."""
        return path.relative_to(self.root).as_posix()

    def require_ui(self) -> None:
        if not self.tokens_dir.is_dir():
            raise RefusedError(f"no ui/tokens folder under {self.root}; run uiw init first")

    def screen_ids(self) -> list[str]:
        if not self.screens_dir.is_dir():
            return []
        return sorted(
            p.name
            for p in self.screens_dir.iterdir()
            if p.is_dir() and (p / "screen.html").is_file()
        )

    def require_screen(self, screen_id: str) -> Path:
        if not SCREEN_ID.match(screen_id) or screen_id not in self.screen_ids():
            known = ", ".join(self.screen_ids()) or "none"
            raise RefusedError(f"no screen named {screen_id!r} (screens: {known})")
        return self.screens_dir / screen_id


def load_yaml[M: BaseModel](path: Path, model: type[M], *, root: Path) -> M:
    """Read YAML with safe_load only, then validate it with a Pydantic model."""
    rel = path.relative_to(root).as_posix()
    try:
        raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise RefusedError(f"{rel} is not valid YAML: {error}") from error
    try:
        return model.model_validate(raw if raw is not None else {})
    except ValidationError as error:
        first = error.errors()[0]
        where = ".".join(str(part) for part in first["loc"]) or "top level"
        raise RefusedError(f"{rel}: {where}: {first['msg']}") from error


def dump_yaml(path: Path, data: Any) -> None:
    """Write YAML in a stable, readable form."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8"
    )
