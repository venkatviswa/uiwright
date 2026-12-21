# INT-010: Checks, handoff and screenshots per app type

- **Release:** 0.1.0
- **SPEC IDs:** CHK-06, HND-02, SHOT-01, TOK-02
- **ADRs touched:** ADR-0006
- **Size:** two days
- **Status:** in progress
- **Mockup:** none

## Why

A frame alone does not make a mobile mockup right. The rules that differ between app types have to be checked, and a coding agent needs to know what to build each part with.

## Scope

- `src/uiwright/app_rules.py`: the rules for one app type, run by `uiw check` on every state.
- Rules: `app-component`, `breakpoint`, `menu-bar`, `tap-target`, `tab-bar`, `safe-area`, `page-heading`.
- `src/uiwright/native.py`: what each kit component becomes in PySide6, HTML and SwiftUI.
- Handoff: app type, sizes, what to build each component with, color values for SwiftUI, acceptance checks per type.
- Qt stylesheet rules for the menu bar, toolbar, status bar and progress bar.
- `uiw screenshot` uses each app type's own sizes; web saves one picture per breakpoint.

## Out of scope

- Measuring a real rendered size or finding overflow, which needs a browser.
- The sample and the board (INT-011).

## Constraints

- A project with no app type gets the same problems, handoff and screenshots as before.
- Offline: tap targets come from the kit's `min-height` rules.
- Tests that must not change: every test under `tests/security/`.

## Decisions made before starting

- See ADR-0006.

## Open questions

- None.

## Departures

- Reading the kit CSS for tap targets showed that a rule straight after a CSS comment was skipped, for contrast too. Comments and `@media` blocks are now removed before the rules are read.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| tests/unit/test_app_rules.py | one failing and one passing case per rule; every kit example passes on its own app types | the rules are not reported |
| tests/unit/test_handoff.py | each type names what to build with; untyped is unchanged | `KeyError: 'app_type'` |
| tests/unit/test_screenshot.py | web saves three sizes, mobile one | only one size is opened |

## Done when

- [ ] Each rule has a failing and a passing case
- [ ] The handoff of a desktop, web and mobile screen each names what to build with
- [ ] Full gate green (`bash scripts/check.sh`)
- [ ] Red run saved in `evidence/red-run.md` and quoted in the report
- [ ] ARCHITECTURE, TEST_PLAN, intent ledger and CHANGELOG Unreleased updated in the same commit
