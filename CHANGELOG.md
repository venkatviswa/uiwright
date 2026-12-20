# Changelog

Release notes for Figma Lite. Each version lists Highlights first (what a user notices), then Upgrade notes (anything they must do), then Added, Changed, Fixed, Security and Known issues. Versions follow semantic versioning. Add to Unreleased in the same commit as the change; `ain release` turns Unreleased into the version.

## Unreleased

### Highlights

- Repository scaffolded with ain-kit v0.2.1; doc set written from the Figma Lite spec draft.

### Upgrade notes

- None.

### Added

- Documentation set and coding standards: SPEC with requirement IDs, ARCHITECTURE, TEST_PLAN, THREAT_MODEL, BUILD_PLAN for 0.1.0.
- `fl` command skeleton with the exit-code contract (INT-001).
- `scripts/check.sh` full gate and CI workflow (INT-001).
- `fl init` writes a starter `ui/` folder; `fl build` turns W3C design tokens into CSS variables, utility classes, a Tailwind theme, Qt stylesheets and Python constants (INT-002, ADR-0002).
- A starter kit of 12 components (button, field, select, checkbox, table, card, tabs, nav rail, dialog, toast, badge, empty state); `fl build` renders every screen in every state to a standalone page and writes a manifest (INT-003).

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
