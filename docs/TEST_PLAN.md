# Test plan

Living document. Each intent updates its rows in the same commit: tests built, test files, and every skip with its reason. A row with no test behind it is a missing test. Acceptance criteria come from [SPEC](SPEC.md).

## 1. Layers

| Layer | Folder | What it proves | Network |
|---|---|---|---|
| Unit and property | `tests/unit/` | One module at a time: token resolution, outputs, kit, render, each lint rule, board, comments, gate, handoff, CLI contract | Blocked |
| Integration | `tests/integration/` | The CLI end to end on the example project, and the demo script | Written |
| Security | `tests/security/` | The rules in AGENTS.md "This repository" and THREAT_MODEL.md | Written |
| Live | any folder, marker `live` | A real headless browser for `uiw screenshot`; skipped unless `-m live` | Allowed |

Network is blocked for every test that is not `live` (a socket guard fixture fails the test on any connection). The `uiw serve` test binds a real socket on 127.0.0.1 and talks to it through a test client that does not open a network connection (it calls the handler directly).

## 2. Fixtures and isolation

- `tests/conftest.py` (INT-001): temporary `HOME` and `UIWRIGHT_DATA_DIR`; socket guard; `workdir` (temporary current folder).
- `started` (INT-002): a project with the starter `ui/` written by `uiw init`.
- `example` (INT-004): a copy of `examples/import-flow/ui`, the synthetic DataLoader++ import flow after its recorded fixes.
- Synthetic data only. The example's states use invented organizations and names.

## 3. Gates (`scripts/check.sh`)

Each gate runs separately and its exit code is checked (`set -euo pipefail`):

1. `uv lock --check`
2. `uv run ruff check .` and `uv run ruff format --check .`
3. `uv run mypy src tests scripts/demo.py scripts/build_skill_zip.py` (scripts/ain is ain-kit's own tooling)
4. `python -I scripts/ain/scan_secrets.py --tracked`
5. `uv run pytest --cov` (not `live`), with the coverage floor from `pyproject.toml` (85%)
6. `uv audit` (skipped only with `--no-audit` on an offline machine, and reported)

## 4. Safety tests (never weakened)

| Test | Rule it proves | SPEC | Release |
|---|---|---|---|
| `tests/conftest.py::_no_network` with every test | No test opens a network connection | CON-01 | 0.1.0 |
| `tests/security/test_offline.py` | no network client imports in the package; `uiw serve` binds 127.0.0.1 only; the board template names no external URL | CON-01, BRD-03 | 0.1.0 |
| `tests/security/test_refusals.py` | Exit 3 leaves `ui/` byte-for-byte unchanged (init over files, handoff without approval, approve with problems) | CLI-01 | 0.1.0 |
| `tests/security/test_inputs.py` | YAML tags that build Python objects are refused; templates cannot reach Python internals; state and comment text is escaped in the board | THR-02, THR-03 | 0.1.0 |
| `tests/unit/test_board.py::test_board_loads_nothing_external` | The board loads nothing from outside the file | BRD-01, AC-03 | 0.1.0 |
| `tests/unit/test_gate.py::test_token_change_makes_approval_stale` | Handoff only from a current approval | GATE-01, AC-04 | 0.1.0 |

## 5. Tests per module

| Module | Test file | Cases | Intent |
|---|---|---|---|
| `cli.py`, `errors.py`, `result.py` | `tests/unit/test_cli_contract.py` | version; unknown command exit 2; each error class to its code; exit 4 with no traceback; JSON shape; text output | INT-001 |
| `init.py` | `tests/unit/test_init.py` | writes the starter tree; refuses over an existing file with nothing written | INT-002 |
| `tokens.py` | `tests/unit/test_tokens.py` | aliases resolve through themes; unknown alias and cycle refused with the path; non-W3C value refused | INT-002 |
| `cli.py` commands | `tests/unit/test_cli_commands.py` | each command through the real CLI: exit codes and JSON | INT-002 onward |
| `outputs.py` | `tests/unit/test_outputs.py` | CSS vars per theme; utilities per spacing step and semantic color; Tailwind theme; QSS per theme; Python constants import | INT-002 |
| `kit.py` | `tests/unit/test_kit.py` | 24 components in kit.yaml match macro files, each app component marked with its type; each macro renders `data-uiw-component`; variants, states, errors and empty text; data escaped; kit shown per app type | INT-003, INT-009 |
| `apps.py`, `frames.py` | `tests/unit/test_apps.py` | init with each type and none; bad type and bad file refused; a screen's own type wins; frame and sizes per type; no type leaves the page as it was; `md:` and `lg:` rules in order; `app.yaml` in the approval hash | INT-009 |
| `render.py`, `build.py` | `tests/unit/test_render.py` | every screen and state rendered standalone; only used utilities inlined; unknown state, undefined variable and syntax error refused with file:line; sandbox blocks Python internals; manifest written | INT-003 |
| `lint.py`, `contrast.py`, `flows.py`, `htmltree.py` | `tests/unit/test_lint.py` | one failing and one passing case per rule (raw color, spacing, unknown component, raw tag, inline style, unknown token, unknown class, contrast per theme, flow screen and control); every starter kit example passes in light and dark; WCAG ratio | INT-004 |
| `app_rules.py`, `css_rules.py` | `tests/unit/test_app_rules.py` | each app type rule with a failing and a passing case; every kit example passes on its own app types; no type gets none of them; rules after a CSS comment are read | INT-010 |
| `board.py` | `tests/unit/test_board.py` | one file; every screen, state, flow and kit example present; nothing external; comment text cannot close the data block; check results carried; screens carry app type, sizes and frame; project name from `app.yaml` | INT-005, INT-011 |
| `comments.py` | `tests/unit/test_comments.py` | add, reply, resolve, list; ids; unknown screen, comment and state refused; empty and huge text | INT-005 |
| `server.py` | `tests/unit/test_server.py` | API adds, replies, resolves, lists; foreign Host, Origin and content type refused; bad and oversized payloads; binds 127.0.0.1 and serves the board | INT-005 |
| `assets/board.html` script | `tests/unit/test_board_script.py` (runs the script in Node on the stand-in page `board_dom.js`; skipped, with the reason, where Node is missing) | open comments, app type groups and filter, three web sizes, focus on a phone, flow player, kit. It checks behavior, not looks | INT-005, INT-011 |
| `gate.py` | `tests/unit/test_gate.py` | approve writes hash; refuses with lint problems or open comments; changes to tokens, kit, states or flows make it stale | INT-006 |
| `handoff.py` | `tests/unit/test_handoff.py` | md and json written with layout tree, components, tokens, states, interactions, checks; refuses when not approved; each app type names what to build with; no type is as before | INT-006, INT-010 |
| `screenshot.py` | `tests/unit/test_screenshot.py` | says plainly when Playwright is missing (exit 3); one PNG per state and theme against a stand-in for Playwright; web at three sizes, mobile at one; a real Chromium run is a manual check on a Mac | INT-006 |
| `scripts/demo.py` | `tests/integration/test_demo.py` | the demo in-process with the socket guard on: AC-01, AC-02, AC-03, AC-04, AC-05, open comment blocks approval | INT-007 |
| `scripts/build_skill_zip.py`, `skill/` | `tests/integration/test_skill.py` | zip holds SKILL.md with valid front matter in one folder, same bytes each build; the skill's reference example passes `uiw check` | INT-007 |

## 6. Acceptance

AC-01 to AC-05 are automated in `tests/integration/test_demo.py` (AC-03 and AC-04 also in the unit tests named in SPEC §5), and AC-06 in `tests/integration/test_app_types_example.py`. The owner's acceptance check is by hand: open `ui/build/board/index.html` from the demo output, switch states and themes, play the import flow, then read one handoff file and judge whether a coding agent could build the screen from it.
