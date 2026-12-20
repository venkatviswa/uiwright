# INT-005: Board, flows and comments

- **Release:** 0.1.0
- **SPEC IDs:** BRD-01, BRD-02, BRD-03
- **ADRs touched:** ADR-0004
- **Size:** one and a half days
- **Status:** in progress
- **Mockup:** none

## Why

Review is the point of Figma Lite: people need to see screens side by side in every state and theme, walk a flow, and leave comments that Claude and the team can act on, without a hosted service.

## Scope

- `fl board`: one self-contained `ui/build/board/index.html` with a screens grid (state, theme, desktop or phone width), a focus view with purpose, `fl check` results and comments, a flow player with outlined hotspots, and a kit gallery.
- `src/figma_lite/comments.py` and `fl comment add | list | reply | resolve`, saving to `ui/comments/<id>.yaml`.
- `src/figma_lite/server.py` and `fl serve`: the board and a comments API on 127.0.0.1 only.

## Out of scope

- Approval badges on the board: INT-006 adds the data.
- PDF export (BRD-04) and threaded comment pins on the canvas.

## Constraints

- The board loads nothing over the network and has no external files (ADR-0004).
- Comment text is shown as text, never as markup; the data block cannot be closed by any text.
- `fl serve` binds 127.0.0.1 only and refuses foreign Host and Origin headers.
- Tests that must not change: tests/unit/test_lint.py, tests/unit/test_render.py. Assertions that may change, and why: none.

## Decisions made before starting

- Previews are iframes built from `srcdoc` so the board works from `file://` (ADR-0004).
- Tests may connect to 127.0.0.1 only; the socket guard in `tests/conftest.py` still refuses every other address.

## Open questions

- None.

## Files that change

- src/figma_lite/**
- tests/**
- docs/adr/0004-self-contained-board-file.md
- docs/adr/README.md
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
| tests/unit/test_comments.py | add writes the file; ids count up; list filters; reply and resolve; resolve twice refused; unknown screen, comment or state refused; empty or huge text | ModuleNotFoundError: figma_lite.comments |
| tests/unit/test_board.py | one file with every screen, state, flow and the kit; nothing external; comment text cannot close the data block; check results carried | ModuleNotFoundError: figma_lite.board |
| tests/unit/test_server.py | add, reply, resolve and list through the API; foreign Host, Origin and content type refused; bad payloads; real loopback round trip | ModuleNotFoundError: figma_lite.comments |
| tests/unit/test_cli_commands.py | comment add, reply, list, resolve and board through the CLI; serve without ui refused | No such command 'comment' (exit 2) |

## Done when

- [x] One self-contained board; flows play; comments add, reply and resolve through the CLI and through `fl serve` on 127.0.0.1
- [x] Board script checked in a scripted DOM (jsdom, outside the repo): grid, theme switch, focus view, Escape, flow player hotspot, kit gallery, phone width, no script errors
- [x] Full gate green (`bash scripts/check.sh --no-audit`)
- [x] Red run saved in `evidence/red-run.md`
- [x] ADR-0004 accepted; ARCHITECTURE, TEST_PLAN, THREAT_MODEL, intent ledger and CHANGELOG Unreleased updated in the same commit
