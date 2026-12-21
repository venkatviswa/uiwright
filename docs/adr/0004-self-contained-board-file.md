# ADR-0004: A self-contained board file

- **Status:** Accepted
- **Date:** December 20, 2026
- **SPEC:** BRD-01, BRD-03, CON-01, DEC-13

## Context

Reviewers need to see every screen, state, theme and flow side by side, and leave comments. A hosted review site would need accounts, a server and a network, and screens of client work would leave the machine. The demo must run offline, and the board should open with a double-click.

Browsers restrict what a page opened from `file://` can load: separate HTML files in iframes, `fetch` of local files and module scripts are blocked or inconsistent across browsers.

## Decision

`uiw board` writes one file, `ui/build/board/index.html`. All data (each screen's rendered markup per state, the CSS, flows, comments, `uiw check` results, kit examples) is inlined as a JSON block, with `<`, `>` and `&` escaped so no text can close the script. The board's own script builds each preview as an iframe from `srcdoc`, with the theme set on `data-theme`. Previews are sandboxed with no scripts; only the flow player's frame may run the small hotspot script, and it can only post a message to the board.

Opened as a file, the board is read-only. `uiw serve` serves the same board on 127.0.0.1 and adds a small JSON API for adding, replying to and resolving comments, which are saved to `ui/comments/<id>.yaml`. The server answers only requests whose Host is 127.0.0.1 or localhost, refuses foreign Origins and anything that is not `application/json`, and caps bodies at 16 KB.

## Consequences

- The board opens offline, by double-click, in any modern browser, and can be shared as one file.
- The file grows with screens and states (shared CSS is stored once; pages carry only their markup and the utilities they use).
- Live commenting needs `uiw serve`; a reviewer without the repo can read a board but not comment. PDF export for such reviewers is BRD-04 (0.2.0).
