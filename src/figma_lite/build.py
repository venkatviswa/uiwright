"""fl build: token outputs (and, from INT-003, rendered screens) in one pass."""

from pathlib import Path

from figma_lite.outputs import python_constants, qss, tailwind_theme, tokens_css, utilities_css
from figma_lite.project import UiProject
from figma_lite.result import CommandResult
from figma_lite.tokens import Tokens, load_tokens


def _write(project: UiProject, path: Path, text: str, written: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    written.append(project.rel(path))


def write_token_outputs(project: UiProject, tokens: Tokens) -> list[str]:
    out = project.build_dir
    written: list[str] = []
    _write(project, out / "tokens.css", tokens_css(tokens), written)
    _write(project, out / "utilities.css", utilities_css(tokens), written)
    _write(project, out / "tailwind.theme.js", tailwind_theme(tokens), written)
    for theme in tokens.theme_names:
        _write(project, out / f"theme-{theme}.qss", qss(tokens, theme), written)
    _write(project, out / "tokens.py", python_constants(tokens), written)
    return written


def build_tokens(project: UiProject) -> CommandResult:
    """Load the tokens (refusing bad ones before writing anything) and write every output."""
    tokens = load_tokens(project)
    written = write_token_outputs(project, tokens)
    return CommandResult(
        command="build",
        summary=f"Built tokens: {len(tokens.semantic_names)} semantic colors, "
        f"{len(tokens.theme_names)} themes",
        written=written,
    )


def build_all(project: UiProject) -> CommandResult:
    """Everything fl build makes. INT-003 adds rendered screens."""
    return build_tokens(project)
