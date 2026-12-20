# INT-001: Repo skeleton and gates

- **Release:** 0.1.0
- **SPEC IDs:** CLI-01, CON-01, CON-03
- **ADRs touched:** none
- **Size:** half a day
- **Status:** done
- **Mockup:** none

## Why

Every later intent needs one `fl` command with a stable exit-code contract, and a gate that fails on any broken check, before real behavior lands.

## Scope

- `pyproject.toml` with the four runtime dependencies (Typer, Jinja2, PyYAML, Pydantic), the dev group and the optional `screenshots` extra.
- `src/figma_lite/cli.py`: the `fl` Typer app, `--version`, `run_command` and `finish` (the one place errors become exit codes).
- `src/figma_lite/errors.py`, `src/figma_lite/result.py`.
- `tests/conftest.py`: socket guard, temporary `HOME` and `FIGMA_LITE_DATA_DIR`.
- `scripts/check.sh`, `.github/workflows/ci.yml`.

## Out of scope

- Every subcommand: INT-002 onward.

## Constraints

- Exit codes follow profile A: 0 done, 1 problems, 2 usage, 3 refused, 4 internal.
- Tests never open a network connection.
- Tests that must not change: none yet. Assertions that may change, and why: none.

## Decisions made before starting

- The CLI is called `fl` (spec draft); the package is `figma_lite`.
- `scripts/check.sh --no-audit` exists only for offline machines; a report must say when audit did not run.

## Open questions

- None.

## Files that change

- pyproject.toml
- uv.lock
- .python-version
- src/figma_lite/**
- tests/**
- scripts/check.sh
- .github/workflows/ci.yml

## Departures

- None.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| tests/unit/test_cli_contract.py | version, unknown command, error-to-exit mapping, JSON shape, text output | ImportError: no `__version__`, `cli`, `errors` or `result` |

## Done when

- [x] `uv run fl --version` prints `fl 0.1.0`; unknown commands exit 2
- [x] Full gate green (`bash scripts/check.sh --no-audit`; audit not reachable from the build sandbox)
- [x] Red run saved in `evidence/red-run.md` and quoted in the report
- [x] ARCHITECTURE, TEST_PLAN, intent ledger and CHANGELOG Unreleased updated in the same commit
