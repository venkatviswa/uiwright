# INT-011: A sample of each app type and a board that shows them

- **Release:** 0.1.0
- **SPEC IDs:** BRD-01, BRD-05, DEMO-02
- **ADRs touched:** ADR-0004, ADR-0006
- **Size:** two days
- **Status:** in progress
- **Mockup:** the sample itself

## Why

The three app types only help if a person can see them. One board has to show a desktop, a web and a mobile mockup next to each other, and it has to be readable on the phone people often open it on.

## Scope

- `examples/import-app-types/`: the DataLoader++ import flow drawn as a desktop app, a web app and a mobile app, in one project, with made-up data.
- Board: screens grouped by app type and drawn in their frames; a web screen at laptop, tablet and phone size together; a filter by app type; the width switch only where a screen has no app type.
- Board on a phone: one column, a focus view that stacks, and a switch between fitting the window and full size.
- The kit view shows each part with the styles of the app type it belongs to.

## Out of scope

- Publishing the board anywhere from `uiw`; it stays a local file.
- Changing the offline demo or its example.

## Constraints

- One self-contained file that loads nothing (BRD-01).
- A project with no app type gets the same board as before.
- Tests that must not change: every test under `tests/security/`.

## Decisions made before starting

- One example project with a type per screen, instead of three projects, so one board compares them and the override gets used for real.

## Open questions

- None.

## Departures

- The board script failed on any screen with an open comment: `count` was only defined inside another function. Fixed here, with a test that runs the board's script.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| tests/unit/test_board.py | screens carry their app type and sizes, framed; kit parts carry their app types; project name comes from `app.yaml` | `KeyError: 'app_type'` |
| tests/unit/test_board_script.py | the board's script runs: open comments, groups, three web sizes, focus on a phone, player, kit | `ReferenceError: count is not defined` |
| tests/integration/test_app_types_example.py | the example has all three types, passes `uiw check`, builds, and its flows play | the folder does not exist |

## Done when

- [ ] One board shows a desktop, a web and a mobile mockup of the same flow
- [ ] The board's script runs in every view, wide and narrow, with an open comment
- [ ] Full gate green (`bash scripts/check.sh`)
- [ ] Red run saved in `evidence/red-run.md` and quoted in the report
- [ ] ARCHITECTURE, TEST_PLAN, intent ledger and CHANGELOG Unreleased updated in the same commit
