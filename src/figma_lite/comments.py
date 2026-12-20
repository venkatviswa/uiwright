"""Review comments, one YAML file per screen (BRD-03)."""

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from figma_lite.errors import RefusedError, UsageError
from figma_lite.project import UiProject, dump_yaml, load_yaml
from figma_lite.render import load_states
from figma_lite.result import CommandResult

MAX_TEXT = 2000
MAX_AUTHOR = 80


class Reply(BaseModel):
    model_config = ConfigDict(extra="forbid")
    author: str
    text: str
    at: str


class Comment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    author: str
    text: str
    status: Literal["open", "resolved"] = "open"
    state: str | None = None
    target: str | None = None
    at: str
    replies: list[Reply] = Field(default_factory=list)
    resolved_by: str | None = None
    resolved_at: str | None = None


class CommentsFile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    screen: str
    comments: list[Comment] = Field(default_factory=list)


def _stamp(now: datetime | None) -> str:
    return (now or datetime.now(UTC)).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _clean(text: str, what: str, limit: int) -> str:
    cleaned = text.strip()
    if not cleaned:
        raise UsageError(f"{what} is empty")
    if len(cleaned) > limit:
        raise UsageError(f"{what} is {len(cleaned)} characters; the limit is {limit}")
    return cleaned


def load_comments(project: UiProject, screen: str) -> CommentsFile:
    project.require_screen(screen)
    path = project.comments_dir / f"{screen}.yaml"
    if not path.is_file():
        return CommentsFile(screen=screen)
    return load_yaml(path, CommentsFile, root=project.root)


def _save(project: UiProject, data: CommentsFile) -> str:
    path = project.comments_dir / f"{data.screen}.yaml"
    dump_yaml(path, data.model_dump(exclude_none=True))
    return project.rel(path)


def _find(data: CommentsFile, comment_id: str) -> Comment:
    for comment in data.comments:
        if comment.id == comment_id:
            return comment
    known = ", ".join(c.id for c in data.comments) or "none"
    raise RefusedError(f"{data.screen} has no comment {comment_id} (comments: {known})")


def open_count(project: UiProject, screen: str) -> int:
    return sum(1 for c in load_comments(project, screen).comments if c.status == "open")


def add_comment(
    project: UiProject,
    screen: str,
    text: str,
    *,
    author: str,
    state: str | None = None,
    target: str | None = None,
    now: datetime | None = None,
) -> CommandResult:
    data = load_comments(project, screen)
    if state is not None and state not in load_states(project, screen).states:
        raise RefusedError(f"{screen} has no state {state!r}")
    numbers = [int(c.id[1:]) for c in data.comments if c.id[1:].isdigit()]
    comment = Comment(
        id=f"c{max(numbers, default=0) + 1}",
        author=_clean(author, "author", MAX_AUTHOR),
        text=_clean(text, "comment", MAX_TEXT),
        state=state,
        target=target,
        at=_stamp(now),
    )
    data.comments.append(comment)
    written = _save(project, data)
    return CommandResult(
        command="comment add",
        summary=f"Added {comment.id} on {screen}",
        written=[written],
        data={"comment": comment.model_dump(exclude_none=True)},
    )


def reply_comment(
    project: UiProject,
    screen: str,
    comment_id: str,
    text: str,
    *,
    author: str,
    now: datetime | None = None,
) -> CommandResult:
    data = load_comments(project, screen)
    comment = _find(data, comment_id)
    comment.replies.append(
        Reply(
            author=_clean(author, "author", MAX_AUTHOR),
            text=_clean(text, "reply", MAX_TEXT),
            at=_stamp(now),
        )
    )
    written = _save(project, data)
    return CommandResult(
        command="comment reply", summary=f"Replied to {comment_id} on {screen}", written=[written]
    )


def resolve_comment(
    project: UiProject, screen: str, comment_id: str, *, author: str, now: datetime | None = None
) -> CommandResult:
    data = load_comments(project, screen)
    comment = _find(data, comment_id)
    if comment.status == "resolved":
        raise RefusedError(f"{comment_id} on {screen} is already resolved")
    comment.status = "resolved"
    comment.resolved_by = _clean(author, "author", MAX_AUTHOR)
    comment.resolved_at = _stamp(now)
    written = _save(project, data)
    return CommandResult(
        command="comment resolve", summary=f"Resolved {comment_id} on {screen}", written=[written]
    )


def all_comments(project: UiProject) -> dict[str, list[dict[str, Any]]]:
    return {
        screen: [c.model_dump(exclude_none=True) for c in load_comments(project, screen).comments]
        for screen in project.screen_ids()
    }


def list_comments(
    project: UiProject, screen: str | None = None, status: str | None = None
) -> CommandResult:
    project.require_ui()
    screens = [screen] if screen else project.screen_ids()
    rows: list[dict[str, Any]] = []
    for screen_id in screens:
        for comment in load_comments(project, screen_id).comments:
            if status is None or comment.status == status:
                rows.append({"screen": screen_id, **comment.model_dump(exclude_none=True)})
    open_total = sum(1 for r in rows if r["status"] == "open")
    lines = [
        f"{r['screen']} {r['id']} [{r['status']}] {r['author']}: {r['text']}"
        + (f" ({len(r['replies'])} replies)" if r.get("replies") else "")
        for r in rows
    ]
    summary = f"{len(rows)} comments, {open_total} open" + (
        "\n" + "\n".join(lines) if lines else ""
    )
    return CommandResult(command="comment list", summary=summary, data={"comments": rows})
