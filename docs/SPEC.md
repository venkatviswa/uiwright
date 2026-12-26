# UIwright: specification

Source: the UIwright spec draft (Claude Doc "UIwright spec", first drafted December 20, 2026 as "Figma Lite spec (draft)"), turned into requirement IDs for the 0.1.0 offline demo. The product is named UIwright (DEC-08, ADR-0005; it was "Figma Lite" in the first draft). Requirements marked 0.1.0 are built in this repo; later ones are the roadmap.

## 1. Vision

### 1.1 Problem

The AI-native SDLC (intent, spec, plan, tasks, code, tests) has nothing at the UI level. Screens are decided in code after the fact, or drawn as one-off mockup boards per intent. There are no shared tokens, no reusable kit and no link from an approved board to the screen that gets built, so mockups and apps drift and coding agents guess at layout.

### 1.2 Goals

UIwright is a screens-as-code review and handoff loop, not a drawing tool. It keeps what Figma gives a project (a shared picture, a design system, clickable flows and developer handoff) and drops the canvas, vector tools and live multiplayer editing.

- **Shared picture:** every screen and its states can be seen and argued over before code exists.
- **One design system:** tokens and components defined once and used by the mockups and the real app.
- **Flows:** screens link into clickable paths.
- **Precise handoff:** a coding agent can build a screen from its handoff file without guessing.
- **Claude does the drawing:** a person writes the intent and approves; Claude drafts, revises and checks.
- **Local-first:** lives in git, runs offline, needs no paid seats, keeps client work on the machine.

Non-goals: freehand vector drawing, live multiplayer, marketing or print design, a hosted service, replacing Figma where a project already uses it, generating the whole production app.

### 1.3 Users and jobs to be done

| Role | Who | Job |
|---|---|---|
| Owner | Venkat, or the architect on an engagement | Writes the intent, asks for screens, approves boards and handoffs |
| Reviewer | Client stakeholder, BA or colleague (later: in 0.2.0 the owner is the only reviewer, DEC-03) | Opens the board, plays flows, leaves comments; needs no git |
| Claude as designer | Claude Code with the UIwright skill | Drafts screens and states, fixes lint findings and comments, writes handoffs |
| Coding agent | Claude Code in the app repo | Builds the screen from its handoff and checks the result against the board |

## 2. Scope and release boundaries

- **0.1.0 Offline demo (this release):** one project folder goes from a plain-language ask to screens built from the kit, `uiw check`, a board with flows and comments, the UI-approved gate and the handoff export, with no network. Claude's drafting step is pre-recorded in the example (DEC-11).
- **0.2.0 Pilot:** the Load Advisor Impact card planned for DataLoader++ 0.7 goes through the loop as a desktop screen, from ask to approved handoff to the built card checked against its board (DEC-07). Also PDF export of the board, variants side by side and screenshots in the handoff by default. The owner is the only reviewer and the board stays a local file (DEC-02, DEC-03).
- **0.3.0 Desktop fidelity:** real Qt render of PySide6 screens and a drift check against the built app.
- **Later:** MCP server over the CLI; publishing a board to a claude.ai Design canvas and pulling comments back; token export to the claude.ai Design System format; Penpot or Figma import.

## 3. Requirements

| ID | Requirement | Priority | Release |
|---|---|---|---|
| CLI-01 | One command, `uiw`, with subcommands `init`, `build`, `check`, `board`, `serve`, `comment`, `approve`, `handoff`, `screenshot`. Every subcommand takes `--root`; those that return data take `--json`. Exit codes: 0 done, 1 problems found, 2 usage error, 3 refused with nothing changed, 4 internal error. | Must | 0.1.0 |
| CLI-02 | `uiw init` writes a `ui/` folder with the starter tokens, kit, an empty `screens/`, `flows/flows.yaml` and `comments/`, and refuses rather than overwrite a file. `--app desktop\|web\|mobile` and `--name` also write `ui/app.yaml` (APP-01). | Must | 0.1.0 |
| TOK-01 | Tokens are W3C Design Tokens (2025.10) JSON: `$value`, `$type`, groups and `{alias}` references. Base tokens live in `ui/tokens/tokens.json`; each theme (light, dark) is a file in `ui/tokens/themes/` whose semantic tokens alias base tokens. Unknown aliases and alias cycles are refused with the token path. | Must | 0.1.0 |
| TOK-02 | `uiw build` writes, from the same tokens: CSS variables (`tokens.css`, one block per theme), utility classes (`utilities.css`), a Tailwind theme (`tailwind.theme.js`), one Qt stylesheet per theme (`theme-<name>.qss`) and Python constants (`tokens.py`). | Must | 0.1.0 |
| KIT-01 | A starter kit of 12 components (button, field, select, checkbox, table, card, tabs, nav rail, dialog, toast, badge, empty state), each a Jinja macro with variants and states as parameters, listed in `ui/kit/kit.yaml` with a one-line usage note Claude reads. Every rendered component carries `data-uiw-component` and, where given, `data-uiw-id`. | Must | 0.1.0 |
| KIT-02 | Twelve more components, four for each app type: menu bar, toolbar, data grid and status bar (desktop); site header, breadcrumbs, steps and pagination (web); nav bar, tab bar, list and sheet (mobile). `kit.yaml` marks which app types a component suits (`apps`); without the mark it suits all three. | Must | 0.1.0 |
| APP-01 | The app type is an input: `desktop`, `web` or `mobile`, set for the project by `uiw init --app` in `ui/app.yaml`. A screen that differs sets `app_type` in its `states.yaml`. With neither, a screen is drawn, checked and handed off as before app types existed. | Must | 0.1.0 |
| APP-02 | Each app type draws its screens in its own frame and sizes: a desktop window (1280 by 800); a web page at laptop 1280, tablet 820 and phone 390; a phone (390 by 844) with safe areas. The frame is hidden from assistive technology and is not part of the screen's source. | Must | 0.1.0 |
| APP-03 | Web screens can use `md:` (768 and up) and `lg:` (1024 and up) versions of the utility classes. | Must | 0.1.0 |
| SCR-01 | A screen is a folder `ui/screens/<id>/` with `screen.html` (Jinja that uses only kit macros, layout tags and uiw utility classes), `states.yaml` (synthetic data per state: empty, loading, error, full) and `notes.md` (purpose and intent link). | Must | 0.1.0 |
| SCR-02 | `uiw build` renders every screen in every state to standalone HTML under `ui/build/screens/<id>/<state>.html`, with the theme switched by a `data-theme` attribute. | Must | 0.1.0 |
| CHK-01 | `uiw check` fails on raw colors (hex, `rgb()`, `hsl()`, `oklch()`, Tailwind arbitrary color values) in screen source. | Must | 0.1.0 |
| CHK-02 | `uiw check` fails on spacing classes outside the token spacing scale and on arbitrary spacing values. | Must | 0.1.0 |
| CHK-03 | `uiw check` fails on calls to components that are not in the kit, and on raw interactive tags (`button`, `input`, `select`, `textarea`, `table`, `dialog`) written outside the kit. | Must | 0.1.0 |
| CHK-04 | `uiw check` fails on text whose contrast with its background is below 4.5:1 in any theme, measured on the rendered output. | Must | 0.1.0 |
| CHK-05 | `uiw check` fails on inline `style` attributes and on color utilities that name no token. Each problem gives the file, line, rule and a one-line fix. | Must | 0.1.0 |
| CHK-06 | `uiw check` adds the rules of the screen's app type, on every state. All types: no component made for another type (`app-component`). Desktop: a menu bar (`menu-bar`). Web: columns and the nav rail fold on a phone (`breakpoint`), one main heading (`page-heading`). Mobile: everything tappable at least 44 high in the kit's styles (`tap-target`), 2 to 5 places in the tab bar (`tab-bar`), nothing fixed over the safe areas (`safe-area`). `md:` and `lg:` classes are refused outside web screens. | Must | 0.1.0 |
| FLW-01 | `ui/flows/flows.yaml` lists named flows as steps `{screen, control, to}`; `uiw check` fails when a screen or control (`data-uiw-id`) in a flow does not exist. | Must | 0.1.0 |
| BRD-01 | `uiw board` writes one self-contained `ui/build/board/index.html` (no network, no external files) that shows screens side by side, switches state and theme (and width, desktop 1280 or phone 390, for screens with no app type), and opens one screen in a focus view. | Must | 0.1.0 |
| BRD-02 | The board plays each flow: hotspot controls are outlined, and clicking one moves to the next screen. | Must | 0.1.0 |
| BRD-05 | The board groups screens by app type and draws each in its frame, a web screen at laptop, tablet and phone size together. It filters by app type, and on a phone it shows one column with a switch between fitting the window and full size. | Must | 0.1.0 |
| BRD-03 | Comments are saved per screen in `ui/comments/<id>.yaml` with author, state, text, status (open or resolved), replies and times. `uiw comment add`, `list`, `reply` and `resolve` edit them from the command line; `uiw serve` serves the board on 127.0.0.1 only and lets the board add, reply to and resolve comments. Opened as a plain file, the board shows comments read-only. | Must | 0.1.0 |
| GATE-01 | `uiw approve <id>` records the UI-approved gate in `ui/approvals.yaml` with a hash of the screen's sources, the kit and the tokens. It refuses while `uiw check` finds problems for the screen or the screen has open comments. An approval goes stale when any hashed source changes. | Must | 0.1.0 |
| HND-01 | `uiw handoff <id>` writes `ui/handoff/<id>.md` and `<id>.json`: purpose and intent link, layout tree, components with their settings, tokens used, states, interactions from flows, accessibility notes, acceptance checks and the screenshot path. It refuses unless the approval is current. | Must | 0.1.0 |
| HND-02 | A screen with an app type also hands off that type, its sizes, what to build each component with (PySide6, HTML and Tailwind, or SwiftUI), the acceptance checks for that type and, for mobile, each color's light and dark value. | Must | 0.1.0 |
| SHOT-01 | `uiw screenshot` saves PNGs of each screen and state, at its app type's sizes (web: one per breakpoint), with Playwright when the optional `screenshots` extra and its browser are installed, and says plainly when they are not. | Should | 0.1.0 |
| DEMO-01 | `scripts/demo.py` runs the whole loop on the example project in a temporary copy, offline, and writes a transcript. | Must | 0.1.0 |
| DEMO-02 | `examples/import-app-types/` draws one import flow as a desktop, a web and a mobile app in one project, with synthetic data, and passes `uiw check`. | Must | 0.1.0 |
| SKL-01 | A Claude skill folder (`skill/uiwright/SKILL.md`) that teaches the loop, and a script that zips it for upload to a company Claude account. | Should | 0.1.0 |
| BRD-04 | Board export to PDF for reviewers without the local server. | Should | 0.2.0 |
| SCR-03 | Variants: two or three layouts of one screen side by side; the picked one kept, the rest archived. | Should | 0.2.0 |
| QT-01 | Real Qt render of PySide6 screens and a drift check against the built app. | Could | 0.3.0 |
| MCP-01 | MCP server over the CLI. | Could | later |

## 4. Constraints

| ID | Constraint |
|---|---|
| CON-01 | Offline: no command opens a network connection. `uiw serve` binds to 127.0.0.1 only. |
| CON-02 | Synthetic data only, in screens, states, tests, fixtures and docs. |
| CON-03 | Python 3.14 and uv; owner's standards, profile A. Runtime dependencies stay well known: Typer, Jinja2, PyYAML, Pydantic. Playwright is an optional extra. |
| CON-04 | No Node or Tailwind binary needed: uiw writes its own token-driven utility CSS with Tailwind-style class names (ADR-0002). |
| CON-05 | Generated files live under `ui/build/` and `ui/handoff/`; people edit only the sources under `ui/`. |

## 5. Acceptance criteria

| ID | Criterion | Test |
|---|---|---|
| AC-01 | The demo script runs end to end with the network blocked and ends with a current approval and handoff files for every screen in the example. | `tests/integration/test_demo.py` |
| AC-02 | Draft v1 of the example's first screen fails `uiw check` with a raw color and a raw button; the recorded fix passes. | `tests/integration/test_demo.py` |
| AC-03 | The board file loads nothing over the network and contains every screen, state and flow in the project. | `tests/unit/test_board.py` |
| AC-04 | Changing a token after approval makes the approval stale and `uiw handoff` refuses (exit 3). | `tests/unit/test_gate.py` |
| AC-05 | Every rendered text and background pair in the example meets 4.5:1 in light and dark. | `tests/integration/test_demo.py` |
| AC-06 | One board shows a desktop, a web and a mobile mockup of the same flow, and all of them pass `uiw check`. | `tests/integration/test_app_types_example.py` |

## 6. Roadmap

0.1.0 offline demo (INT-001 to INT-011), then the 0.2.0 pilot on the DataLoader++ Load Advisor Impact card, then 0.3.0 desktop fidelity. The open decisions were settled on December 26, 2026 (ADR-0007); durations are set when the 0.2.0 intents are drafted.

## 7. Decisions

### 7.1 Owner decisions

The spec draft ended with ten open questions. The demo used a proposed default for each; Venkat settled all ten by December 26, 2026 (ADR-0007). One follow-up is still due: the trademark search under DEC-08, before any release.

| ID | Question | Decision | Decided | Record |
|---|---|---|---|---|
| DEC-01 | Target apps | Desktop, web and mobile mockups, with the app type as an input. HTML mockups for all three; Qt stylesheets from the same tokens; real Qt render in 0.3.0. | December 21, 2026 | ADR-0006 |
| DEC-02 | Where the board lives | A local file: one self-contained HTML board, with `uiw serve` on 127.0.0.1 for comments. Publishing to a claude.ai Design canvas comes later, if others review. | December 26, 2026 | ADR-0004, ADR-0007 |
| DEC-03 | Reviewers | Only the owner for now, through the local server. Clients or colleagues who comment without git would need a hosted board, which is not planned. | December 26, 2026 | ADR-0007 |
| DEC-04 | Own tool or ain-kit module | A separate tool, the `uiw` CLI in this repo, scaffolded and run with ain-kit. | December 26, 2026 | ADR-0007 |
| DEC-05 | CLI language | Python 3.14. | December 26, 2026 | ADR-0007 |
| DEC-06 | Kit format | Jinja macros that render plain HTML. | December 26, 2026 | ADR-0007 |
| DEC-07 | Pilot project | The Load Advisor Impact card planned for DataLoader++ 0.7. The DataLoader++ privacy screens, the earlier candidate, were built on December 26, 2026, before a pilot could start. | December 26, 2026 | ADR-0007 |
| DEC-08 | Open source and name | UIwright, CLI `uiw`; public on GitHub under the Apache License 2.0 from December 21, 2026. **Still due:** a trademark search on the name before any release. | December 21, 2026 | ADR-0005 |
| DEC-09 | Penpot role | Not used. Penpot or Figma import stays on the Later list. | December 26, 2026 | ADR-0007 |
| DEC-10 | Company Claude | The skill ships as an uploadable zip (`scripts/build_skill_zip.py`). | December 26, 2026 (built December 20) | INT-007, ADR-0007 |

### 7.2 Decided for 0.1.0

| ID | Decision | Record |
|---|---|---|
| DEC-11 | In the offline demo, Claude's draft of each screen is pre-recorded in the example (written by Claude from the ask in `examples/import-flow/ask.md`), because a live model call needs the network. | ADR-0003 |
| DEC-12 | uiw generates utility CSS from tokens instead of running Tailwind. | ADR-0002 |
| DEC-13 | The board is one self-contained file with every screen inlined, so it works from `file://`, offline and on a work machine. | ADR-0004 |
