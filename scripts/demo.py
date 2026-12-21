"""Offline end-to-end demo of UIwright (DEMO-01, AC-01).

Runs the whole loop on the example in examples/import-flow with no network:
ask -> Claude's recorded draft -> uiw check catches two mistakes -> fix -> board ->
reviewer comment -> approval refused while the comment is open -> revision ->
comment resolved -> UI approved -> handoff for the coding agent.

Usage: uv run python scripts/demo.py [--out demo-run]
Writes the project to OUT/project and a transcript of every command to OUT/transcript.md.
"""

import argparse
import shlex
import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EXAMPLE = REPO / "examples" / "import-flow"
REVIEWER = "Priya (reviewer)"
COMMENT = "Show how many rows loaded and failed before the table, so nobody has to count."
REPLY = "Added loaded and failed counts above the table, with a Needs fixing badge."

Invoke = Callable[[list[str]], tuple[int, str]]


@dataclass
class Step:
    title: str
    command: str = ""
    code: int | None = None
    output: str = ""
    note: str = ""


@dataclass
class Demo:
    out: Path
    invoke: Invoke
    steps: list[Step] = field(default_factory=list)

    @property
    def project(self) -> Path:
        return self.out / "project"

    def uiw(self, title: str, *args: str, expect: int = 0, note: str = "") -> Step:
        argv = [*args, "--root", str(self.project)]
        code, output = self.invoke(argv)
        shown = "uiw " + shlex.join([*args, "--root", "project"])
        step = Step(title, shown, code, output.replace(str(self.project), "project"), note)
        self.steps.append(step)
        if code != expect:
            raise SystemExit(f"demo stopped: `{shown}` exited {code}, expected {expect}\n{output}")
        return step

    def note(self, title: str, note: str) -> None:
        self.steps.append(Step(title, note=note))

    def apply_draft(self, version: str, why: str) -> None:
        draft = EXAMPLE / "drafts" / version
        for source in sorted(draft.rglob("*")):
            if source.is_file():
                target = self.project / "ui" / source.relative_to(draft)
                if source.name == "flows.yaml":
                    target = self.project / "ui" / "flows" / "flows.yaml"
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
        files = sorted(str(p.relative_to(draft)) for p in draft.rglob("*") if p.is_file())
        self.note(f"Claude's draft {version} (recorded)", f"{why}\n\nFiles: {', '.join(files)}")


def subprocess_invoke(argv: list[str]) -> tuple[int, str]:
    """Run the real uiw command line in a child process."""
    done = subprocess.run(  # noqa: S603 - fixed interpreter and our own module
        [sys.executable, "-m", "uiwright", *argv],
        capture_output=True,
        text=True,
        check=False,
    )
    return done.returncode, (done.stdout + done.stderr).strip()


def run(out: Path, invoke: Invoke = subprocess_invoke) -> Demo:
    """Run every step; raise SystemExit if any command exits with an unexpected code."""
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    demo = Demo(out, invoke)
    demo.note("The ask", (EXAMPLE / "ask.md").read_text(encoding="utf-8").split("> ", 1)[1].strip())
    demo.uiw("Start a ui/ folder with tokens and the kit", "init")
    demo.apply_draft("v1", "Claude read ui/kit/kit.yaml and drafted three screens and a flow.")
    demo.uiw("Build tokens and render every state", "build")
    demo.uiw(
        "Check the draft",
        "check",
        expect=1,
        note="uiw check catches the raw button, its hex colors and inline style, and the control id the flow needs.",
    )
    demo.apply_draft(
        "v2", "Claude replaced the raw button with kit.button and the id the flow uses."
    )
    demo.uiw("Check again", "check")
    demo.uiw("Build the review board", "board")
    demo.uiw(
        "The reviewer comments on the results screen",
        *("comment", "add", "load-results", COMMENT, "--author", REVIEWER, "--state", "full"),
    )
    demo.uiw(
        "Approval is refused while a comment is open",
        *("approve", "load-results", "--by", REVIEWER),
        expect=3,
    )
    demo.apply_draft("v3", "Claude revised the results screen to answer the comment.")
    demo.uiw("Check the revision", "check")
    demo.uiw(
        "Claude replies", "comment", "reply", "load-results", "c1", REPLY, "--author", "Claude"
    )
    demo.uiw("The reviewer resolves the comment", "comment", "resolve", "load-results", "c1")
    for screen in ("import-file", "map-fields", "load-results"):
        demo.uiw(f"UI approved: {screen}", "approve", screen, "--by", REVIEWER)
    demo.uiw("Where every screen stands", "status")
    demo.uiw("Handoff for the coding agent", "handoff")
    demo.uiw("Rebuild the board with the approvals", "board")
    write_transcript(demo)
    return demo


def write_transcript(demo: Demo) -> Path:
    lines = [
        "# UIwright offline demo transcript",
        "",
        "Generated by `scripts/demo.py`. No network was used; Claude's drafts are recorded",
        "files from `examples/import-flow/drafts/` (ADR-0003).",
        "",
    ]
    for number, step in enumerate(demo.steps, 1):
        lines += [f"## {number}. {step.title}", ""]
        if step.note:
            lines += [step.note, ""]
        if step.command:
            lines += ["```text", f"$ {step.command}", step.output, f"(exit {step.code})", "```", ""]
    path = demo.out / "transcript.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--out", type=Path, default=REPO / "demo-run", help="output folder")
    args = parser.parse_args()
    demo = run(args.out.resolve())
    board = demo.project / "ui" / "build" / "board" / "index.html"
    print(f"Demo finished: {len(demo.steps)} steps.")
    print(f"Transcript: {demo.out / 'transcript.md'}")
    print(f"Board:      {board}")
    print(f"Handoff:    {demo.project / 'ui' / 'handoff'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
