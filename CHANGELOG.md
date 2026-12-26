# Changelog

Release notes for UIwright. Each version lists Highlights first (what a user notices), then Upgrade notes (anything they must do), then Added, Changed, Fixed, Security and Known issues. Versions follow semantic versioning. Add to Unreleased in the same commit as the change; `ain release` turns Unreleased into the version.

## Unreleased

### Highlights

- Repository scaffolded with ain-kit v0.2.1; doc set written from the UIwright spec draft.
- The product is now called UIwright, and its command is `uiw` (it was Figma Lite and `fl`).
- One command runs the whole loop offline, from a plain-language ask to an approved handoff file for a coding agent.
- Mockups come in three types, desktop app, web app and mobile app, and the type is an input: `uiw init --app desktop|web|mobile`.

### Upgrade notes

- If you made a `ui/` folder with an earlier build, rename the kit's `fl-` class prefix to `uiw-` and the `data-fl-` attributes to `data-uiw-`, then run `uiw build` (INT-008).
- A `ui/` folder made earlier keeps working with no app type. To give it one, run `uiw init --app TYPE --name NAME --root NEW-FOLDER`, copy that folder's `ui/app.yaml` and `ui/kit/` over your own (keep your changes to the kit), then run `uiw check`. Approvals go stale, because their sources changed.

### Added

- Apache License 2.0: `LICENSE`, `NOTICE` (copyright Venkat Viswanathan) and the license fields in `pyproject.toml`.
- Documentation set and coding standards: SPEC with requirement IDs, ARCHITECTURE, TEST_PLAN, THREAT_MODEL, BUILD_PLAN for 0.1.0.
- `uiw` command skeleton with the exit-code contract (INT-001).
- `scripts/check.sh` full gate and CI workflow (INT-001).
- `uiw init` writes a starter `ui/` folder; `uiw build` turns W3C design tokens into CSS variables, utility classes, a Tailwind theme, Qt stylesheets and Python constants (INT-002, ADR-0002).
- A starter kit of 12 components (button, field, select, checkbox, table, card, tabs, nav rail, dialog, toast, badge, empty state); `uiw build` renders every screen in every state to a standalone page and writes a manifest (INT-003).
- `uiw check` finds raw colors, spacing off the scale, components outside the kit, raw interactive tags, inline styles, unknown classes, text below 4.5:1 contrast in any theme and broken flows, each with file, line and a fix (INT-004).
- `uiw board` writes one self-contained review board (screens side by side in every state, light and dark, desktop and phone widths, a focus view, a flow player and a kit gallery); `uiw comment` and `uiw serve` (127.0.0.1 only) add, reply to and resolve comments (INT-005, ADR-0004).
- `uiw approve`, `uiw status` and `uiw handoff`: the UI-approved gate records a hash of every source and goes stale on any change; handoff writes one Markdown and one JSON file per approved screen for a coding agent (INT-006).
- `uiw screenshot` saves a PNG per state and theme when the optional Playwright extra is installed (INT-006).
- Offline end-to-end demo: `uv run python scripts/demo.py` takes the DataLoader++ import example from the ask, through Claude's recorded drafts, `uiw check`, the board, a review comment and approval, to the handoff, and writes a transcript (INT-007, ADR-0003).
- The UIwright Claude skill in `skill/uiwright/`; `scripts/build_skill_zip.py` packages it as an uploadable zip (INT-007).
- App type as an input (INT-009, ADR-0006): `uiw init --app` writes `ui/app.yaml`; `app_type` in a screen's `states.yaml` overrides it. Each type has its own frame (window, browser, phone with safe areas), four components of its own, and web screens get `md:` and `lg:` utility classes.
- Checks per app type (INT-010): components made for another type, breakpoints, one main heading (web), menu bar (desktop), 44-point tap targets, tab bar size and safe areas (mobile). The handoff names what to build each part with: PySide6, HTML and Tailwind, or SwiftUI. `uiw screenshot` takes web screens at laptop, tablet and phone widths. Qt stylesheets style menus, toolbars, status bars and progress bars.
- The board groups screens by app type, draws each in its frame, shows a web screen at laptop, tablet and phone size together, filters by type and reads on a phone. `examples/import-app-types/` draws one import flow as all three (INT-011).

### Changed

- The spec's ten open decisions are settled (SPEC §7.1, ADR-0007): the board stays a local file, the owner is the only reviewer, `uiw` stays a separate Python tool with a Jinja kit, Penpot is not used, and the 0.2.0 pilot is the DataLoader++ Load Advisor Impact card. A trademark search is still due before any release.
- Renamed Figma Lite to UIwright: package `uiwright`, command `uiw`, CSS and data-attribute prefix `uiw-`, skill zip `uiwright-skill.zip`, environment variable `UIWRIGHT_DATA_DIR` (INT-008, ADR-0005).

### Fixed

- `uiw check` skipped a kit CSS rule that came straight after a comment, so its text contrast was not measured (INT-010).
- The board stopped drawing when a screen had an open comment (INT-011).
- On Windows, git turned line endings into CRLF, so the skill zip's SKILL.md front matter did not match and CI failed; `.gitattributes` now keeps LF everywhere.

### Security

- Nothing yet.

### Known issues

- See BUILD_PLAN.md "Known issues".

<!--
Template for a release:

## X.Y.Z (YYYY-MM-DD)

### Highlights
### Upgrade notes
### Added
### Changed
### Fixed
### Security
### Known issues
-->
