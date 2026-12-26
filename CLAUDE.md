# UIwright: build brief for Claude Code

Coding standards: @AGENTS.md (read it whole; it is short on purpose).

## 1. What this is

UIwright (working name) is a screens-as-code review and handoff loop for Venkat's AI-native SDLC: design tokens, a component kit and screens live as files in a project's `ui/` folder, and the `uiw` CLI builds them, lints them, lays them out on a board with flows and comments, records the UI-approved gate and exports a handoff file a coding agent builds from. The property that matters most: it all runs locally and offline, with sources in git.

Stack: Python 3.14, uv, Typer, Jinja2, PyYAML, Pydantic; Playwright optional for screenshots.
Platforms: macOS, Linux and Windows; the board is one HTML file any browser opens.

## 2. Context hygiene (read first)

**Start of every session (including after /clear):** read this file, then `git branch --show-current` and `git log --oneline -5`, then the next unfinished intent in `BUILD_PLAN.md` and its folder `docs/intents/INT-NNN-*/intent.md`. Say in three lines what the intent needs, then write its first failing test. Failing tests should exist within about 10 minutes.

**The human will /clear** after every intent commit, at every release boundary, and mid-release once context gets large. So commit as soon as an intent is green, never leave work uncommitted, and keep `BUILD_PLAN.md` "Known issues" current.

**Keep context small:**
- Never read SPEC, ARCHITECTURE or TEST_PLAN whole: `rg -n` the intent's IDs and read only those lines.
- Run tests quietly with short tracebacks; pipe long output through `tail -n 40`; read files by line range.
- Run the full gate once per intent, before the commit.

**If compaction happened:** run the full gate, commit what is green, say "compacted, INT-NNN committed" and stop.

**Handoff note** (when asked, or close to auto-compact mid-intent): `.task-notes/INT-NNN-handoff.md` (gitignored), under 40 lines: files changed, tests and status, decisions made, next 3 actions. Then stop.

## 3. Where things are

| Path | What it is | How to read it |
|---|---|---|
| `BUILD_PLAN.md` | Releases in order, each broken into intents; Known issues | Read the current intent only |
| `docs/intents/INT-NNN-*/` | `intent.md` (scope, guardrails, done-when), `design.md` when needed, `evidence/` | Read the current intent's folder |
| `docs/SPEC.md` | Requirements with IDs, decisions, roadmap. Source of truth | `rg` the intent's IDs |
| `docs/ARCHITECTURE.md` | Layers, modules, boundaries, data model, tech stack table | `rg` the module's section |
| `docs/TEST_PLAN.md` | Test layers, fixtures, tests per module, gates | `rg` the module's rows |
| `docs/adr/` | One ADR per decision | Read the ADRs that touch a module before changing it |
| `docs/THREAT_MODEL.md`, `docs/RELEASE.md` | Threats and their tests; release checklist | `rg` the topic |
| `docs/REVIEW.md`, `scripts/ain/` | Review standard; small stdlib checks (scope, secrets) | Before a commit or PR |
| `docs/delivery/intent-ledger.md` | Intent to SPEC IDs to commit and tag | `ain close-intent` updates it |
| `docs/intents/BACKLOG.md` | Parked ideas, no IDs | Add one line; never build from it |
| `AGENTS.md`, `docs/standards/` | Coding standards core and topic files | Open only the file AGENTS.md names for the task |

## 4. Rules that are never relaxed

1. **Test first.** Write the intent's tests from TEST_PLAN, run them, see them fail, and save the failing run (test names and the failure line, pasted, not summarized) to the intent's `evidence/red-run.md`. Tests written against code that already exists can't fail first; say so in `intent.md`.
2. **Never delete or weaken a safety test to make an intent pass.** If a test must move, name its replacement and show it covers the same case first.
3. **Synthetic data only** in code, tests, fixtures, docs and defaults. If the app keeps data on disk, tests point it at a temporary folder through `UIWRIGHT_DATA_DIR`.
4. **Python 3.14 and uv only:** `uv add`, never pip; commit `uv.lock`; `uv sync --frozen` in CI.
5. **No secrets in logs, output, arguments or files.** Never ask for, store or print passwords, tokens or keys.
6. **Decisions are recorded.** A change that makes or reverses a design decision adds an ADR in the same commit, with the next free number in `docs/adr/`. Open decisions in SPEC belong to the owner: if an intent needs one, stop and ask.
7. **No live or paid calls without asking.** Tests use fakes. Stop and ask before any live call or network install.
8. **Offline always.** No command opens a network connection; `uiw serve` binds to 127.0.0.1 only (`tests/security/test_offline.py`).
9. **Refuse rather than half-do.** On exit 3 nothing under `ui/` has changed (`tests/security/test_refusals.py`).
10. **The board is one self-contained file.** No external scripts, styles or fonts (`tests/unit/test_board.py`).
11. **Handoff only from a current approval.** A changed screen, kit, token or flow makes the approval stale (`tests/unit/test_gate.py`).
12. **YAML is read with `safe_load` only, and screen text is autoescaped** (`tests/security/test_inputs.py`).

## 5. Git and releases

- One branch per release: `build/X.Y.Z-slug`. One commit per intent: `<type>: INT-NNN <what>`. Push after each commit.
- Never chain a gate and `git commit` in one command; check each gate's exit code.
- Start an intent with `ain new-intent`; finish it with `ain close-intent INT-NNN` before the commit; cut a release with `ain release X.Y.Z`. ain prints the git commands; it never commits, tags or pushes.
- Release done = every intent's done-when met and green on the full gate, a short ARCHITECTURE and TEST_PLAN check against what was built, a code review of the release diff, the owner's acceptance check, then `ain release`. See `docs/RELEASE.md`.

## 6. How to work

1. One intent at a time. Finish, commit, then the next. Don't read ahead.
2. Before a new kind of module, open the standards file AGENTS.md names for it.
3. Fast loop: only the affected tests. Full gate (`bash scripts/check.sh`) only before a commit.
4. Stop after 3 failures of the same test; report what you tried and your best guess.
5. Log, don't rabbit-hole: anything outside the intent is one line in BUILD_PLAN "Known issues" or `docs/intents/BACKLOG.md`.
6. Before a commit, run the checks in `scripts/ain/` that the project uses (scope, secrets; see its README). Review the diff with the three passes in `docs/REVIEW.md` and list the findings in the PR.
7. Docs move with the code: in the same commit, update ARCHITECTURE for new modules, TEST_PLAN rows, the intent ledger and CHANGELOG Unreleased.
8. Open design choices are decided before an intent starts. If the intent needs a choice SPEC leaves open, raise it in one line and wait.

## 7. End-of-intent report

INT-NNN and commit hash · tests added / total passing · each gate and its result · red run quoted from `evidence/red-run.md` · what was not verified · Known issues added · next intent · "ready for /clear".

## 8. Status

Current release: 0.1.0 Offline demo. All eleven intents are done (INT-001 to INT-011, December 20 and 21, 2026); the release is not tagged yet. The owner checked the desktop, web and mobile mockups by eye on December 26, 2026, and settled the open decisions in SPEC §7.1 the same day (ADR-0007). Next: draft the 0.2.0 intents for the pilot on the DataLoader++ Load Advisor Impact card. A trademark search is due before any release (DEC-08). Known gaps are in BUILD_PLAN.md "Known issues".
