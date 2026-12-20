"""The UI-approved gate: approvals.yaml with a hash of everything a screen depends on (GATE-01)."""

import hashlib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from figma_lite.comments import load_comments
from figma_lite.errors import RefusedError
from figma_lite.lint import check_project
from figma_lite.project import UiProject, dump_yaml, load_yaml
from figma_lite.result import CommandResult


class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    hash: str
    by: str
    at: str
    note: str | None = None


class ApprovalsFile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    approvals: dict[str, Approval] = Field(default_factory=dict)


def _files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*") if p.is_file()) if folder.is_dir() else []


def source_hash(project: UiProject, screen: str) -> str:
    """SHA-256 over the screen folder, the kit, the tokens and flows.yaml (paths and bytes)."""
    folder = project.require_screen(screen)
    digest = hashlib.sha256()
    paths = _files(folder) + _files(project.kit_dir) + _files(project.tokens_dir)
    if project.flows_file.is_file():
        paths.append(project.flows_file)
    for path in paths:
        digest.update(project.rel(path).encode("utf-8") + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def load_approvals(project: UiProject) -> ApprovalsFile:
    if not project.approvals_file.is_file():
        return ApprovalsFile()
    return load_yaml(project.approvals_file, ApprovalsFile, root=project.root)


def approval_states(project: UiProject) -> dict[str, dict[str, Any]]:
    """For each screen: status none, current or stale, with who approved it and when."""
    approvals = load_approvals(project).approvals
    out: dict[str, dict[str, Any]] = {}
    for screen in project.screen_ids():
        approval = approvals.get(screen)
        if approval is None:
            out[screen] = {"status": "none"}
            continue
        status = "current" if approval.hash == source_hash(project, screen) else "stale"
        out[screen] = {"status": status, "by": approval.by, "at": approval.at}
    return out


def require_current(project: UiProject, screen: str) -> Approval:
    project.require_screen(screen)
    approval = load_approvals(project).approvals.get(screen)
    if approval is None:
        raise RefusedError(f"{screen} is not approved; run fl approve {screen} first")
    if approval.hash != source_hash(project, screen):
        raise RefusedError(
            f"the approval of {screen} ({approval.by}, {approval.at}) is stale: its screen, "
            f"the kit, the tokens or the flows changed since; review and run fl approve {screen} again"
        )
    return approval


def approve(
    project: UiProject,
    screen: str,
    *,
    by: str,
    note: str | None = None,
    now: datetime | None = None,
) -> CommandResult:
    """Record the UI-approved gate, refusing while fl check finds problems or comments are open."""
    project.require_screen(screen)
    own = f"ui/screens/{screen}/"
    problems = [
        p for p in check_project(project).problems if p.file.startswith(own) or p.rule == "flow"
    ]
    if problems:
        listing = "; ".join(p.as_text() for p in problems[:3])
        raise RefusedError(f"fl check finds {len(problems)} problems for {screen}: {listing}")
    open_ids = [c.id for c in load_comments(project, screen).comments if c.status == "open"]
    if open_ids:
        word = "comment" if len(open_ids) == 1 else "comments"
        raise RefusedError(
            f"{screen} has {len(open_ids)} open {word} ({', '.join(open_ids)}); resolve {'it' if len(open_ids) == 1 else 'them'} first"
        )
    if not by.strip():
        raise RefusedError("an approval needs a name (--by)")
    data = load_approvals(project)
    stamp = (now or datetime.now(UTC)).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    data.approvals[screen] = Approval(
        hash=source_hash(project, screen), by=by.strip(), at=stamp, note=note
    )
    dump_yaml(project.approvals_file, data.model_dump(exclude_none=True))
    return CommandResult(
        command="approve",
        summary=f"UI approved: {screen}, by {by.strip()} at {stamp}",
        written=[project.rel(project.approvals_file)],
    )


def status(project: UiProject) -> CommandResult:
    """One line per screen: states, check problems, open comments, approval."""
    from figma_lite.render import load_states

    project.require_ui()
    problems = check_project(project).problems
    states = approval_states(project)
    rows: list[dict[str, Any]] = []
    for screen in project.screen_ids():
        own = f"ui/screens/{screen}/"
        rows.append(
            {
                "screen": screen,
                "states": list(load_states(project, screen).states),
                "problems": sum(1 for p in problems if p.file.startswith(own)),
                "open_comments": sum(
                    1 for c in load_comments(project, screen).comments if c.status == "open"
                ),
                "approval": states[screen]["status"],
            }
        )
    lines = [
        f"{r['screen']}: {len(r['states'])} states, {r['problems']} problems, "
        f"{r['open_comments']} open comments, approval {r['approval']}"
        for r in rows
    ]
    flow_problems = sum(1 for p in problems if p.rule == "flow")
    if flow_problems:
        lines.append(f"flows: {flow_problems} problems")
    return CommandResult(
        command="status",
        summary="\n".join(lines) or "No screens yet",
        data={"screens": rows, "flow_problems": flow_problems},
    )
