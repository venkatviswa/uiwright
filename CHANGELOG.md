# Changelog

Release notes for Figma Lite. Each version lists Highlights first (what a user notices), then Upgrade notes (anything they must do), then Added, Changed, Fixed, Security and Known issues. Versions follow semantic versioning. Add to Unreleased in the same commit as the change; `ain release` turns Unreleased into the version.

## Unreleased

### Highlights

- Repository scaffolded with ain-kit v0.2.1; doc set written from the Figma Lite spec draft.
- One command runs the whole loop offline, from a plain-language ask to an approved handoff file for a coding agent.

### Upgrade notes

- None.

### Added

- Documentation set and coding standards: SPEC with requirement IDs, ARCHITECTURE, TEST_PLAN, THREAT_MODEL, BUILD_PLAN for 0.1.0.
- `fl` command skeleton with the exit-code contract (INT-001).
- `scripts/check.sh` full gate and CI workflow (INT-001).
- `fl init` writes a starter `ui/` folder; `fl build` turns W3C design tokens into CSS variables, utility classes, a Tailwind theme, Qt stylesheets and Python constants (INT-002, ADR-0002).
- A starter kit of 12 components (button, field, select, checkbox, table, card, tabs, nav rail, dialog, toast, badge, empty state); `fl build` renders every screen in every state to a standalone page and writes a manifest (INT-003).
- `fl check` finds raw colors, spacing off the scale, components outside the kit, raw interactive tags, inline styles, unknown classes, text below 4.5:1 contrast in any theme and broken flows, each with file, line and a fix (INT-004).
- `fl board` writes one self-contained review board (screens side by side in every state, light and dark, desktop and phone widths, a focus view, a flow player and a kit gallery); `fl comment` and `fl serve` (127.0.0.1 only) add, reply to and resolve comments (INT-005, ADR-0004).
- `fl approve`, `fl status` and `fl handoff`: the UI-approved gate records a hash of every source and goes stale on any change; handoff writes one Markdown and one JSON file per approved screen for a coding agent (INT-006).
- `fl screenshot` saves a PNG per state and theme when the optional Playwright extra is installed (INT-006).
- Offline end-to-end demo: `uv run python scripts/demo.py` takes the DataLoader++ import example from the ask, through Claude's recorded drafts, `fl check`, the board, a review comment and approval, to the handoff, and writes a transcript (INT-007, ADR-0003).
- The Figma Lite Claude skill in `skill/figma-lite/`; `scripts/build_skill_zip.py` packages it as an uploadable zip (INT-007).

### Changed

- Nothing yet.

### Fixed

- Nothing yet.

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
