"""Results shared by text and --json output, so the two cannot disagree."""

from typing import Any

from pydantic import BaseModel, Field


class Problem(BaseModel):
    """One finding: where, which rule, what is wrong and how to fix it."""

    file: str
    line: int = 0
    rule: str
    message: str
    fix: str = ""

    def as_text(self) -> str:
        where = f"{self.file}:{self.line}" if self.line else self.file
        tail = f" Fix: {self.fix}" if self.fix else ""
        return f"{where}: [{self.rule}] {self.message}.{tail}"


class CommandResult(BaseModel):
    """What a command did. Problems make the exit code 1."""

    command: str
    summary: str
    written: list[str] = Field(default_factory=list)
    problems: list[Problem] = Field(default_factory=list)
    data: dict[str, Any] = Field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.problems

    def as_text(self) -> str:
        lines = [self.summary]
        lines += [f"  wrote {path}" for path in self.written]
        lines += [f"  {problem.as_text()}" for problem in self.problems]
        return "\n".join(lines)

    def as_json(self) -> dict[str, Any]:
        doc = self.model_dump()
        doc["ok"] = self.ok
        return doc
