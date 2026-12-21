# UIwright

Screens as code for apps built with Claude. You describe a screen in plain words; Claude drafts it from your own component kit and design tokens; the `uiw` command line checks it, renders every state in light and dark, and builds a local review board where people compare screens and leave comments. Once a person approves a screen, `uiw handoff` writes one file per screen that a coding agent builds from. Everything runs on your machine with no network.

Mockups come in three types, **desktop app, web app and mobile app**, and the type is an input. Each type has its own frame, components, checks and build notes.

It is not a drawing tool and has no shared canvas. It is for teams that already build with Claude and want the UI agreed before the code is written.

**Status:** 0.1.0, offline demo. See [BUILD_PLAN.md](BUILD_PLAN.md) for what is next and its known issues.

## Run the demo on a Mac

You need [uv](https://docs.astral.sh/uv/) (`brew install uv`). uv fetches Python 3.14 itself if you don't have it.

```bash
cd uiwright
uv sync
uv run python scripts/demo.py
open demo-run/project/ui/build/board/index.html
```

The demo takes the DataLoader++ import example (`examples/import-flow/`, all synthetic) through 20 steps: the ask, Claude's first draft, `uiw check` catching a raw button and hex colors, the fix, the board, a reviewer's comment, approval refused while that comment is open, the revision, approval of all three screens and the handoff. Claude's drafts are recorded files so it runs offline ([ADR-0003](docs/adr/0003-recorded-claude-drafts-in-the-demo.md)). It writes:

- `demo-run/transcript.md`: every command, its output and exit code
- `demo-run/project/ui/build/board/index.html`: the review board (one file; open it straight from Finder)
- `demo-run/project/ui/handoff/*.md` and `*.json`: what a coding agent builds from

To comment from the board itself instead of the command line:

```bash
uv run uiw serve --root demo-run/project
```

Then open the address it prints (127.0.0.1 only, this machine).

## Pick the app type

| Type | Drawn as | Built with, per the handoff |
|---|---|---|
| `desktop` | A window, 1280 by 800 | PySide6 |
| `web` | A browser page at laptop, tablet and phone size | HTML and Tailwind |
| `mobile` | A phone, 390 by 844, with safe areas | SwiftUI |

`uiw init --app` sets it for the project (in `ui/app.yaml`). A screen that differs sets `app_type: mobile` in its own `states.yaml`. With no type set, `uiw` works as it did before types existed.

[`examples/import-app-types/`](examples/import-app-types/README.md) draws one import flow all three ways on one board.

## Use it on your own project

```bash
uv run uiw init --app web --name "My App" --root ~/code/my-app   # or desktop, or mobile
# ask Claude (with the skill) to draft screens into ui/screens/
uv run uiw check --root ~/code/my-app       # fix what it lists
uv run uiw board --root ~/code/my-app
uv run uiw approve import-file --by "Your Name" --root ~/code/my-app
uv run uiw handoff --root ~/code/my-app
```

`uv run uiw --help` lists every command. Exit codes: 0 done, 1 problems found, 2 usage error, 3 refused, 4 internal error. Every command takes `--json`.

Optional screenshots (one PNG per state and theme):

```bash
uv sync --extra screenshots
uv run playwright install chromium
uv run uiw screenshot --root demo-run/project
```

## The Claude skill

`skill/uiwright/` tells Claude how to draft screens from your kit, run `uiw check` until clean, answer review comments and wait for a person's approval before the handoff. Build the uploadable zip with:

```bash
uv run python scripts/build_skill_zip.py     # writes dist/uiwright-skill.zip
```

Upload that zip as a custom skill in Claude; on a company account, upload it there the same way.

## For developers

```bash
bash scripts/check.sh      # ruff, mypy, secrets scan, pytest with coverage, uv audit
```

Requirements: Python 3.14 and uv. Built intent by intent with ain-kit; see [CLAUDE.md](CLAUDE.md).

## Docs map

| Document | What it holds | Read it when |
|---|---|---|
| [CLAUDE.md](CLAUDE.md) | Build brief for coding agents: workflow, context hygiene, rules never relaxed, git and release flow | You (or an agent) start a build session |
| [AGENTS.md](AGENTS.md) | Coding standards core and this repository's rules | You write or review code |
| [docs/standards/](docs/standards/README.md) | Standards topic files | AGENTS.md points you to one |
| [docs/SPEC.md](docs/SPEC.md) | Specification with requirement IDs, decisions and roadmap | You need the "what" and "why" of a feature |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Layers, modules, boundaries, data model, tech stack | You add a module or a dependency |
| [docs/TEST_PLAN.md](docs/TEST_PLAN.md) | Test layers, fixtures, tests per module, gates | You write tests or check coverage |
| [docs/adr/](docs/adr/README.md) | Architecture decision records | You change a design decision |
| [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) | Threats, controls and the tests that prove them | You touch sign-in, storage, logging or writes |
| [docs/RELEASE.md](docs/RELEASE.md) | Release checklist | You cut a release |
| [BUILD_PLAN.md](BUILD_PLAN.md) | Releases in order, broken into intents; known issues | You pick the next piece of work |
| [docs/intents/](docs/intents/BACKLOG.md) | One folder per intent (intent, design, evidence); backlog of parked ideas | You start or review an intent |
| [docs/delivery/intent-ledger.md](docs/delivery/intent-ledger.md) | Each intent traced to SPEC IDs, commit and tag | You audit what shipped and why |
| [CHANGELOG.md](CHANGELOG.md) | Release notes per version | You upgrade or announce a release |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to propose and land a change | You want to contribute |
| [SECURITY.md](SECURITY.md) | How to report a vulnerability privately | You found a security problem |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Community standards | Before you take part |

Scaffolded with [ain-kit](https://github.com/venkatviswa/ain-kit) v0.2.1.

## License

Apache License 2.0; see [LICENSE](LICENSE) and [NOTICE](NOTICE). Copyright 2026 Venkat Viswanathan.
