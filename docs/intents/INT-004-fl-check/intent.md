# INT-004: fl check

- **Release:** 0.1.0
- **SPEC IDs:** CHK-01, CHK-02, CHK-03, CHK-04, CHK-05, FLW-01
- **ADRs touched:** none
- **Size:** one day
- **Status:** in progress
- **Mockup:** none

## Why

Claude's drafts are only safe to reuse if a machine says they stay on the kit and the tokens. `fl check` is that machine: it is what turns a natural-language draft into screen code a team can trust, and it is the first condition of the "UI approved" gate.

## Scope

- Source rules on each `screen.html`, line by line: raw colors, spacing off the scale, kit calls to components that do not exist, raw interactive tags, inline styles, color classes that name no token, any other class that is not an fl utility.
- Rendered rules: text contrast of at least 4.5:1 in every theme and state, worked out from the token colors that the utility classes and `kit.css` give each element; flows whose screens, states or controls do not exist; templates that do not render.
- `src/figma_lite/contrast.py`, `htmltree.py`, `flows.py`, `lint.py`; `fl check [--screen ID] [--json]`, exit 1 on problems.

## Out of scope

- The board and flow playback: INT-005.
- Contrast of non-text elements (borders, icons) and of colors set outside tokens.

## Constraints

- Each problem gives file, line, rule, message and a one-line fix.
- Disabled controls and `aria-hidden` text are exempt from contrast, as WCAG allows.
- Tests that must not change: tests/unit/test_kit.py, tests/unit/test_render.py. Assertions that may change, and why: none.

## Decisions made before starting

- Contrast is measured from token colors, not by a browser: `fl` resolves each text element's color and background from utility classes and the plain class and tag selectors in `kit.css`. This keeps the check offline and fast; anything outside those rules falls back to `fg` on `surface`.

## Open questions

- None.

## Files that change

- src/figma_lite/**
- tests/**
- docs/ARCHITECTURE.md
- docs/TEST_PLAN.md
- docs/delivery/intent-ledger.md
- CHANGELOG.md

## Departures

- None.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| tests/unit/test_lint.py | clean screen passes; every kit example passes in both themes; one failing case per rule; problem text shape; flows with missing control or screen; bad flows file refused; WCAG ratio | ModuleNotFoundError: figma_lite.contrast |
| tests/unit/test_cli_commands.py | `fl check` exits 1 with problems and 0 when clean | No such command 'check' (exit 2) |

## Done when

- [x] Every rule has a failing and a passing case; problems carry file, line, rule and fix; exit 1 on problems
- [x] Full gate green (`bash scripts/check.sh --no-audit`)
- [x] Red run saved in `evidence/red-run.md`
- [x] TEST_PLAN, intent ledger and CHANGELOG Unreleased updated in the same commit
