# INT-008: Rename to UIwright

- **Release:** 0.1.0
- **SPEC IDs:** CLI-01, SKL-01, DEC-08
- **ADRs touched:** ADR-0005
- **Size:** half a day; a mechanical rename across the repo
- **Status:** in progress
- **Mockup:** none

## Why

Venkat wants a better name than Figma Lite for the repo and the product, and picked UIwright with the command `uiw`.

## Scope

- Package `figma_lite` → `uiwright`, project name and lock file, console script `fl` → `uiw`.
- Error class `FlError` → `UiwError`; board data global `__FL_DATA__` → `__UIW_DATA__`.
- Kit CSS prefix `fl-` → `uiw-`; markup attributes `data-fl-*` → `data-uiw-*`; environment variable `FIGMA_LITE_DATA_DIR` → `UIWRIGHT_DATA_DIR`.
- Review board labels, handoff files, demo transcript, examples, skill folder and zip name.
- Every current md file (README, CLAUDE.md, SPEC, ARCHITECTURE, TEST_PLAN, THREAT_MODEL, SECURITY, BUILD_PLAN, CHANGELOG, ADRs 0002 to 0004, skill references); new ADR-0005.

## Out of scope

- Closed intents INT-001 to INT-007 and their evidence keep the old name as history.
- A trademark search (DEC-08, before any public release).
- Creating or renaming a GitHub repo; nothing is pushed.

## Constraints

- No behaviour change: the same 134 tests pass with only names changed.
- The demo still runs offline in 20 steps.
- Tests that must not change: none beyond names. Assertions that may change, and why: strings and imports that carry the product name.

## Decisions made before starting

- Name UIwright, CLI `uiw` (Venkat, December 21, 2026).
- Prefix `uiw-` for CSS and data attributes, so markup matches the command name.

## Open questions

- None.

## Files that change

- pyproject.toml
- uv.lock
- .ain-kit/answers.yml
- .gitignore
- CLAUDE.md
- AGENTS.md
- CONTRIBUTING.md
- SECURITY.md
- src/**
- tests/**
- scripts/**
- skill/**
- examples/**
- .github/**

## Departures

- None.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| all modules under tests/ | imports `uiwright`, invokes `uiw` | `ModuleNotFoundError: No module named 'uiwright'` at collection |

## Done when

- [x] No `figma_lite`, `figma-lite`, `Figma Lite`, `fl` command or `fl-` prefix left outside closed intents (grep)
- [x] All 134 tests pass; the demo runs 20 steps; the skill zip is `dist/uiwright-skill.zip`
- [x] Full gate green (`bash scripts/check.sh`)
- [x] Red run saved in `evidence/red-run.md` and quoted in the report
- [x] ARCHITECTURE, TEST_PLAN, intent ledger and CHANGELOG Unreleased updated in the same commit
