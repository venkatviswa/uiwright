---
name: figma-lite
description: Design app screens as code with the Figma Lite `fl` CLI. Use when the user asks for screens, a UI, mockups, a screen flow or a design review for an app, or says "Figma Lite" or "fl". Drafts screens from the project's own component kit and design tokens, fixes what `fl check` finds, builds a local review board for comments, and after a person approves, writes a handoff file a coding agent builds from.
---

# Figma Lite

Screens are files: W3C design tokens in `ui/tokens/`, a component kit of Jinja macros in `ui/kit/`, and one folder per screen in `ui/screens/<id>/` with `screen.html`, `states.yaml` and `notes.md`. The `fl` CLI checks them, renders every state in light and dark, builds a review board, records the "UI approved" gate and writes the handoff. Read `references/workflow.md` for each command and `references/screen-format.md` before drafting.

## Before you start

1. Check `fl --version` works. If not, the user installs Figma Lite from its repo with `uv sync` and runs commands as `uv run fl ...`. Do not install anything without their yes.
2. If the project has no `ui/` folder, run `fl init`.
3. Read `ui/kit/kit.yaml` and `ui/tokens/themes/light.json`. Use only those components and the semantic color names listed there.

## Drafting screens

- One folder per screen under `ui/screens/<id>/` (lowercase, hyphens). Write `notes.md` first: a heading, one paragraph on the screen's purpose, and `Intent: <ID>` if the work has an intent.
- `states.yaml` has a `title` and every state the person needs (usually `empty`, `loading`, `error`, `full`), each with the data that state shows. Use **synthetic data only**: invented names, files and numbers, never anything copied from a real customer or record.
- `screen.html` uses `kit.<component>(...)` for every control, layout tags (`div`, `main`, `header`, `section`, `nav`, `h1`-`h3`, `p`, `ul`, `li`, `span`) and fl utility classes with token names (`p-6`, `gap-4`, `text-fg-muted`, `bg-surface-raised`). Branch on `state` (`{% if state == "error" %}`); every variable you use must exist in every state, or use `state` checks.
- Never write raw `<button>`, `<input>`, `<select>`, `<textarea>`, `<table>` or `<dialog>`, hex or rgb colors, `style=` attributes, or spacing off the scale. Give every control a flow uses an `id=`.
- Flows go in `ui/flows/flows.yaml`: steps of `{screen, state, control, to, to_state, say}`.

## The loop

1. `fl check` and fix every problem it lists. Each line gives file, line, rule and a fix. Repeat until it prints "No problems".
2. `fl board`, then tell the person where the board is (`ui/build/board/index.html`) and that `fl serve` lets reviewers comment from it on this machine.
3. Read comments with `fl comment list`. Change the screens to answer each one, `fl check` again, then `fl comment reply <screen> <id> "<what you changed>" --author Claude`. Leave resolving to the reviewer unless they ask you to resolve it.
4. Approval belongs to a person. Never run `fl approve` on your own; when the person says a screen is approved, run `fl approve <screen> --by "<their name>"` with the name they give.
5. `fl handoff` writes `ui/handoff/<id>.md` and `.json`. Build the app screen from the handoff file, not from memory of the draft. If `fl handoff` says an approval is stale, something changed after sign-off: show what changed and ask for approval again.

## Reporting

Tell the person what you drafted, what `fl check` caught and fixed, where the board is, and which screens wait on their approval. Keep it short.
