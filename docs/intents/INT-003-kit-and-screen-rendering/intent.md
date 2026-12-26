# INT-003: Kit and screen rendering

- **Release:** 0.1.0
- **SPEC IDs:** KIT-01, SCR-01, SCR-02
- **ADRs touched:** none
- **Size:** one day
- **Status:** done
- **Mockup:** none

## Why

Screens are only reusable if they are built from one kit. Claude drafts screens by calling kit macros, and every rendered element says which component it came from, so `fl check` and coding agents can trace it.

## Scope

- Starter kit in `ui/kit/`: `kit.yaml` (name, usage, parameters, example for each component), 12 macro files and `kit.css` that uses only token variables.
- `src/figma_lite/kit.py`: loads the kit and builds a sandboxed, autoescaping, strict Jinja environment with every macro under `kit`.
- `src/figma_lite/render.py`: renders one screen in one state to a standalone page with the token CSS, only the utilities it uses and the kit CSS inlined.
- `fl build` now also writes `ui/build/screens/<id>/<state>.html`, `ui/build/kit.css` and `ui/build/manifest.json`.

## Out of scope

- Lint rules and contrast: INT-004.
- The board: INT-005.

## Constraints

- Screens run in Jinja's immutable sandbox with autoescape and strict undefined; template errors are refused with file and line (exit 3).
- Rendered pages load nothing external: no links and no scripts.
- Tests that must not change: tests/unit/test_cli_contract.py, tests/unit/test_outputs.py. Assertions that may change, and why: none.

## Decisions made before starting

- Kit components are Jinja macros (DEC-06 default, decided December 26, 2026); the board switches theme by changing `data-theme`, so screens render once per state.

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

- None.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| tests/unit/test_kit.py | 12 components with macro files; each renders its mark; button variant and state; field error announced; table empty text; card body; data escaped | ModuleNotFoundError: figma_lite.kit |
| tests/unit/test_render.py | each state standalone; only used utilities inlined; unknown state; undefined variable and syntax error refused with file:line; sandbox blocks internals; states.yaml validated; build writes states and manifest | ModuleNotFoundError: figma_lite.render |

## Done when

- [x] `fl init` writes the kit; `fl build` renders every screen in every state with `data-fl-component` marks
- [x] Full gate green (`bash scripts/check.sh --no-audit`)
- [x] Red run saved in `evidence/red-run.md`
- [x] ARCHITECTURE, TEST_PLAN, THREAT_MODEL, intent ledger and CHANGELOG Unreleased updated in the same commit
