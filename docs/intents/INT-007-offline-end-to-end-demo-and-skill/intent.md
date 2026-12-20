# INT-007: Offline end-to-end demo and skill

- **Release:** 0.1.0
- **SPEC IDs:** DEMO-01, SKL-01, AC-01, AC-02, AC-03, AC-04, AC-05
- **ADRs touched:** ADR-0003
- **Size:** one day
- **Status:** in progress
- **Mockup:** none

## Why

Venkat wants to see the whole idea work before building more: from a plain-language ask to a handoff file a coding agent can build from, on his own laptop with no network, and a skill he can upload to his company Claude account.

## Scope

- `examples/import-flow/`: the ask and Claude's three recorded drafts of the DataLoader++ import flow (three screens, nine states, one flow), all synthetic.
- `scripts/demo.py`: runs the 20 steps with the real `fl` commands and writes `transcript.md`.
- `skill/figma-lite/` (SKILL.md and two references) and `scripts/build_skill_zip.py`.
- `tests/integration/` (demo and skill) and `tests/security/` (offline, refusals, inputs).
- ADR-0003; README rewritten with steps for a Mac; small fixes found by the demo (board counts read "1 flow", handoff picks the richest state for its layout and lists each state once, "resolve it first").

## Out of scope

- A live call to Claude in the demo (ADR-0003).
- Screenshots in a real browser (no Chromium in the build sandbox).

## Constraints

- No network in the demo or its tests; the integration test runs the demo in-process with the socket guard on.
- Synthetic data only in the example.
- Tests that must not change: tests/unit/test_gate.py, tests/unit/test_handoff.py, tests/unit/test_board.py. Assertions that may change, and why: none.

## Decisions made before starting

- Claude's drafts are recorded files (ADR-0003, DEC-11).
- The demo writes to `demo-run/` (gitignored) so the board path is easy to open on a Mac.
- The skill never runs `fl approve` on its own; approval is a person's.

## Open questions

- None.

## Files that change

- examples/**
- scripts/demo.py
- scripts/build_skill_zip.py
- scripts/check.sh
- skill/**
- src/figma_lite/**
- tests/**
- docs/adr/0003-recorded-claude-drafts-in-the-demo.md
- docs/adr/README.md
- docs/ARCHITECTURE.md
- docs/TEST_PLAN.md
- docs/delivery/intent-ledger.md
- .gitignore
- SECURITY.md
- CHANGELOG.md
- README.md
- BUILD_PLAN.md

## Departures

- None.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| tests/integration/test_demo.py | AC-01 to AC-05 on the demo, open comment blocks approval | FileNotFoundError: scripts/demo.py |
| tests/integration/test_skill.py | zip shape and front matter; reference example passes fl check | FileNotFoundError: scripts/build_skill_zip.py |

## Done when

- [x] `uv run python scripts/demo.py` runs all 20 steps offline and ends with three approved screens and six handoff files
- [x] The recorded v1 draft fails `fl check` with a raw color and a raw button, and v2 passes (AC-02)
- [x] The skill zip builds with SKILL.md in one folder, and the skill's own example passes `fl check`
- [x] Demo transcript, final board and handoff files saved in `evidence/demo-run/`
- [x] Full gate green (`bash scripts/check.sh`)
- [x] Red run saved in `evidence/red-run.md` and quoted in the report
- [x] ARCHITECTURE, TEST_PLAN, intent ledger and CHANGELOG Unreleased updated in the same commit
