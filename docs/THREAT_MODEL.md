# Threat model

Each threat names the control and the test that proves it; a control with no test is an open item in BUILD_PLAN "Known issues".

## Assets

- Screen sources and review comments, which on a client engagement can describe unreleased client systems.
- The approval record: it decides what a coding agent builds.
- The owner's machine: `uiw` reads and writes files under the project folder and runs a local web server.

## Trust boundaries

1. The owner and the `uiw` CLI on their machine.
2. Files in the project's `ui/` folder (written by the owner, by Claude or by a reviewer's comment).
3. A browser on the same machine talking to `uiw serve` on 127.0.0.1.
4. Anything off the machine: never contacted.

## Threats and controls

| ID | Threat | Control | Test | Release |
|---|---|---|---|---|
| THR-01 | Client screens or comments leave the machine | No network code; server binds 127.0.0.1; board loads nothing external | `tests/security/test_offline.py`, `tests/unit/test_board.py` | 0.1.0 |
| THR-02 | A YAML file builds Python objects when loaded | `yaml.safe_load` only, then Pydantic models | `tests/security/test_inputs.py`, `tests/unit/test_render.py` | 0.1.0 |
| THR-03 | Text in states or comments injects script into the board, or a screen template reaches Python internals | Jinja immutable sandbox with autoescape and strict undefined; comments inserted as text nodes in the board | `tests/security/test_inputs.py` | 0.1.0 |
| THR-04 | The comments API writes outside `ui/comments/`, or another site drives it from the reviewer's browser | Screen IDs checked against existing screen folders and a strict pattern; server answers only Host 127.0.0.1 or localhost, refuses foreign Origins and non-JSON bodies, caps bodies at 16 KB | `tests/unit/test_comments.py`, `tests/unit/test_server.py` | 0.1.0 |
| THR-05 | A stale board gets built into the app | Approval hash over every source; handoff refuses on mismatch | `tests/unit/test_gate.py` | 0.1.0 |
| THR-06 | Real client data in mockups | Synthetic data rule (CLAUDE.md §4.3) and the skill's instructions | review only | 0.1.0 |

## Out of scope

- Other users on the same machine reaching `uiw serve`: it has no sign-in. Run it only while reviewing.
- Authentication, hosting and multi-user review: not in 0.1.0.
