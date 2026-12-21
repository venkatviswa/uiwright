# Example: DataLoader++ import flow

The project the offline demo (`uv run python scripts/demo.py`) builds. Everything here is synthetic.

| Path | What it is |
|---|---|
| `ask.md` | What the person asked Claude for, in plain words |
| `drafts/v1/` | Claude's first draft of three screens and one flow, **recorded** so the demo runs with no network. It carries two planted mistakes (a raw `<button>` with hex colors and inline style), so `uiw check` has something to catch |
| `drafts/v2/` | The fix Claude made from `uiw check`'s output: the kit button with the id the flow expects |
| `drafts/v3/` | The revision Claude made after the reviewer's comment: loaded and failed counts above the results table |

The drafts are recorded, not generated live (ADR-0003). With the skill installed, Claude writes the same kind of files from `ask.md`; the demo shows every step after that with the real `uiw` commands.
