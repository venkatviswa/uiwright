# Architecture

Living document. Update it in the same commit as any new module, layer rule or dependency. Requirements live in [SPEC.md](SPEC.md); this file says where they are built. Versions are pinned only in the lockfile, never here.

## 1. Shape

```mermaid
flowchart LR
  ask[Plain-language ask or intent] -->|Claude drafts| screens
  tokens[ui/tokens: W3C JSON, light and dark] --> build
  kit[ui/kit: Jinja macros + kit.yaml] --> build
  screens[ui/screens/id: screen.html, states.yaml, notes.md] --> build
  build[uiw build] --> out[ui/build: tokens.css, utilities.css, tailwind theme, QSS, tokens.py, rendered screens]
  out --> check[uiw check: raw colors, spacing, kit, contrast, flows]
  out --> board[uiw board: one self-contained HTML]
  flows[ui/flows/flows.yaml] --> board
  comments[ui/comments/id.yaml] <--> serve[uiw serve on 127.0.0.1]
  board --> serve
  check --> approve[uiw approve: UI-approved gate, ui/approvals.yaml]
  comments --> approve
  approve --> handoff[uiw handoff: ui/handoff/id.md + .json]
  handoff --> agent[Coding agent builds the screen]
```

Everything is a file in the project's `ui/` folder. `uiw` reads the sources (tokens, kit, screens, flows, comments), writes generated files under `ui/build/` and `ui/handoff/`, and keeps two small state files a person can read: `ui/comments/<id>.yaml` and `ui/approvals.yaml`.

## 2. Layers and allowed imports

| Layer | Modules | May import | Must not import |
|---|---|---|---|
| CLI | `cli.py` | every core module, Typer | nothing imports it |
| Commands | `init.py`, `build.py`, `lint.py`, `board.py`, `comments.py`, `server.py`, `gate.py`, `handoff.py`, `screenshot.py` | model and support modules | `cli.py`, Typer |
| Model | `apps.py`, `frames.py`, `tokens.py`, `outputs.py`, `kit.py`, `render.py`, `flows.py`, `contrast.py`, `htmltree.py`, `css_rules.py`, `app_rules.py`, `native.py`, `project.py` | support modules, Jinja2, PyYAML, Pydantic | commands, `cli.py` |
| Support | `errors.py`, `result.py` | standard library, Pydantic | everything above |

`screenshot.py` imports Playwright lazily, inside the function, so the package works without the optional extra.

## 3. Modules

| Module | Responsibility | SPEC | First intent |
|---|---|---|---|
| `cli.py` | Typer app `uiw`; parses flags, calls one core function, prints text or JSON, maps errors to exit codes | CLI-01 | INT-001 |
| `errors.py` | `UiwError` and subclasses, each with its exit code (2 usage, 3 refused, 4 internal) | CLI-01 | INT-001 |
| `result.py` | `Problem` and `CommandResult`, shared by text and `--json` output | CLI-01, CHK-05 | INT-001 |
| `project.py` | Finds `ui/` under `--root`; paths; loads YAML through Pydantic models | CLI-02, SCR-01 | INT-002 |
| `init.py` | `uiw init`: copies the starter `ui/` from package data, refusing to overwrite | CLI-02 | INT-002 |
| `apps.py` | The three app types, their sizes and breakpoints; reads `ui/app.yaml` and a screen's own `app_type` | APP-01, APP-02 | INT-009 |
| `frames.py`, `assets/frame.css` | The desktop window, browser bar and phone drawn around a screen | APP-02 | INT-009 |
| `tokens.py` | Loads W3C tokens and theme files; resolves aliases; refuses unknown aliases and cycles | TOK-01 | INT-002 |
| `outputs.py` | Writes tokens.css, utilities.css, tailwind.theme.js, theme-NAME.qss, tokens.py | TOK-02 | INT-002 |
| `kit.py` | Loads `kit.yaml` and the macro files; builds the Jinja environment with `kit` in scope | KIT-01 | INT-003 |
| `render.py` | Renders each screen in each state to standalone HTML | SCR-02 | INT-003 |
| `build.py` | `uiw build`: token outputs (INT-002), then rendered screens (INT-003) in one pass | TOK-02, SCR-02 | INT-002, INT-003 |
| `htmltree.py` | Parses rendered HTML into a small element tree (tag, classes, `data-uiw-*`, text) | CHK-04, HND-01 | INT-004 |
| `contrast.py` | WCAG relative luminance and contrast ratio | CHK-04 | INT-004 |
| `lint.py` | `uiw check`: source rules (colors, spacing, kit, style, tokens) and rendered rules (contrast, flows) | CHK-01 to CHK-06, FLW-01 | INT-004 |
| `css_rules.py` | Reads the kit's plain CSS rules: which selector matches an element, and the `min-height` it gets | CHK-04, CHK-06 | INT-010 |
| `app_rules.py` | The rules each app type adds to `uiw check` | CHK-06 | INT-010 |
| `native.py` | What each kit component becomes in PySide6, HTML or SwiftUI, and the acceptance checks per type | HND-02 | INT-010 |
| `flows.py` | Loads and validates `flows.yaml` | FLW-01, BRD-02 | INT-004 |
| `board.py` | `uiw board`: one self-contained HTML with every screen, state, flow and comment inlined; screens carry their app type, frame and sizes | BRD-01, BRD-02, BRD-05 | INT-005, INT-011 |
| `comments.py` | Reads and writes `ui/comments/<id>.yaml`: add, reply, resolve, list | BRD-03 | INT-005 |
| `server.py` | `uiw serve`: stdlib HTTP server on 127.0.0.1 for the board and the comments API | BRD-03, CON-01 | INT-005 |
| `gate.py` | `uiw approve`: source hash, checks, `ui/approvals.yaml`, staleness | GATE-01 | INT-006 |
| `handoff.py` | `uiw handoff`: layout tree, components, tokens used, states, interactions, checks; md and json | HND-01 | INT-006 |
| `screenshot.py` | `uiw screenshot`: Playwright PNGs when installed, a plain refusal when not | SHOT-01 | INT-006 |
| `starter/` | Package data: starter tokens (W3C JSON), theme files, 24 kit macros (12 shared, 4 per app type) and `kit.yaml` | CLI-02, KIT-01, KIT-02 | INT-002 |
| `assets/board.html` | Board page template (vanilla JS and CSS, no external files); groups screens by app type | BRD-01, BRD-05 | INT-005, INT-011 |
| `scripts/demo.py` | Runs the example from ask to handoff in `demo-run/` (or `--out`), applying the recorded drafts (ADR-0003), and writes `transcript.md` | DEMO-01 | INT-007 |
| `examples/import-flow/` | The synthetic DataLoader++ import flow: the ask and Claude's three recorded drafts | DEMO-01 | INT-007 |
| `examples/import-app-types/` | One import flow as a desktop, a web and a mobile app; kit and tokens come from `uiw init` | DEMO-02 | INT-011 |
| `skill/uiwright/` | The Claude skill folder; `scripts/build_skill_zip.py` zips it | SKL-01 | INT-007 |

## 4. Data model

Project layout (`ui/` inside any repo):

```
ui/
  app.yaml                      optional: app type (desktop, web, mobile) and name
  tokens/tokens.json            base tokens, W3C format
  tokens/themes/light.json      semantic tokens aliasing base tokens
  tokens/themes/dark.json
  kit/kit.yaml                  component registry: name, app types, params, usage, example
  kit/*.html                    one Jinja macro per component
  screens/<id>/screen.html      Jinja using kit macros, layout tags and utilities
  screens/<id>/states.yaml      synthetic data per state; optional app_type
  screens/<id>/notes.md         purpose, intent link, acceptance notes
  flows/flows.yaml              named flows: steps {screen, control, to}
  comments/<id>.yaml            review comments with status and replies
  approvals.yaml                UI-approved gate: screen, hash, by, at
  build/                        generated (git-ignored)
  handoff/<id>.md, <id>.json    generated, committed with the approval
```

Utility classes come from tokens: `bg-*`, `text-*` and `border-*` for each semantic color; `p-*`, `px-*`, `py-*`, `m-*`, `gap-*` and friends for each spacing step; `rounded-*`, `text-<size>`, `font-<weight>`, `shadow-*`; plus a fixed set of layout classes (`flex`, `grid`, `items-center` and so on) listed in `outputs.py`. Web screens may prefix any of them with `md:` or `lg:` (ADR-0006).

The approval hash is SHA-256 over the screen folder's files, the kit folder, the token files, `flows.yaml` and, when it exists, `app.yaml`, in sorted path order.

## 5. Tech stack

| Component | Choice | Why | License | Layer |
|---|---|---|---|---|
| Runtime | Python 3.14 | Owner's standard | PSF | all |
| Packaging | uv | Owner's standard | Apache-2.0 / MIT | tooling |
| Tests | pytest, pytest-cov | Owner's standard | MIT | tests |
| Lint and types | Ruff, mypy | Owner's standard | MIT | tooling |
| Validation | Pydantic | Schemas at boundaries (YAML, comments API) | MIT | model |
| CLI | Typer | Several subcommands; profile A allows it | MIT | CLI |
| Templates | Jinja2 | Kit macros and screens; autoescape on | BSD-3-Clause | model |
| YAML | PyYAML (`safe_load` only) | states, flows, comments, approvals | MIT | model |
| Screenshots (optional) | Playwright for Python | Headless Chromium PNGs; `screenshots` extra | Apache-2.0 | commands |
