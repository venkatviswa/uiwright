# INT-006: UI-approved gate and handoff

- **Release:** 0.1.0
- **SPEC IDs:** GATE-01, HND-01, SHOT-01, AC-04
- **ADRs touched:** none
- **Size:** one day
- **Status:** in progress
- **Mockup:** none

## Why

Planning and coding should start only from screens a person signed off, and the coding agent needs one file per screen that says exactly what to build. If anything changes after sign-off, the approval has to go stale on its own.

## Scope

- `src/figma_lite/gate.py`, `fl approve SCREEN --by NAME [--note]` and `fl status`: records `ui/approvals.yaml` with a SHA-256 over the screen folder, `ui/kit`, `ui/tokens` and `ui/flows.yaml`; refuses while `fl check` reports problems for the screen or any flow, or comments are open.
- `src/figma_lite/handoff.py` and `fl handoff [SCREEN]`: `ui/handoff/<id>.md` and `.json` (purpose, intent link, layout, components, tokens, states, interactions, accessibility, acceptance checks, screenshots); refuses unless the approval is current.
- `src/figma_lite/screenshot.py` and `fl screenshot [SCREEN] [--width desktop|phone]`: PNG per state and theme through the optional Playwright extra, with a plain refusal when it is not installed.
- Board cards show "UI approved" or "approval stale" from the same data.

## Out of scope

- Signing approvals with a key; the hash shows change, not identity.
- Running a real browser for screenshots in this sandbox (see Departures).

## Constraints

- No network; Playwright stays an optional extra, imported only by `fl screenshot`.
- Handoff writes nothing when any requested screen is unapproved or stale.
- Tests that must not change: tests/unit/test_board.py, tests/unit/test_lint.py. Assertions that may change, and why: none.

## Decisions made before starting

- Approval needs a name with `--by`; there is no default approver.
- `fl handoff` with no screen covers every screen and refuses if any one is not current.

## Open questions

- None.

## Files that change

- src/figma_lite/**
- tests/**
- docs/ARCHITECTURE.md
- docs/TEST_PLAN.md
- docs/THREAT_MODEL.md
- docs/delivery/intent-ledger.md
- CHANGELOG.md

## Departures

- None. Screenshots are tested against a stand-in for Playwright; no Chromium could run here, so a real capture is a manual check on a Mac.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| tests/unit/test_gate.py | approve, refusals, stale after token/kit/states/flows change | ModuleNotFoundError: figma_lite.gate |
| tests/unit/test_handoff.py | md and json content; refusal without approval | ModuleNotFoundError: figma_lite.gate |
| tests/unit/test_screenshot.py | missing Playwright is explained | ModuleNotFoundError: figma_lite.screenshot |

## Done when

- [x] `fl approve` refuses with check problems or open comments and records a current approval otherwise
- [x] Any change to tokens, kit, the screen folder or flows makes the approval stale and `fl handoff` exits 3 (AC-04)
- [x] `fl handoff` writes the md and json with all eight sections
- [x] `fl screenshot` explains how to install Playwright when missing and writes one PNG per state and theme with it
- [x] Full gate green (`bash scripts/check.sh`)
- [x] Red run saved in `evidence/red-run.md` and quoted in the report
- [x] ARCHITECTURE, TEST_PLAN, intent ledger and CHANGELOG Unreleased updated in the same commit
