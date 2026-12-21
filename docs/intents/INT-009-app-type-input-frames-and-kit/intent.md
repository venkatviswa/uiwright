# INT-009: App type as an input, with a frame and kit for each

- **Release:** 0.1.0
- **SPEC IDs:** APP-01, APP-02, APP-03, KIT-02, CLI-02
- **ADRs touched:** ADR-0006 (new), ADR-0002 (extended)
- **Size:** two days
- **Status:** in progress
- **Mockup:** none

## Why

Venkat asked for three types of mockup, desktop app, web app and mobile app, with the type given as an input.

## Scope

- `src/uiwright/apps.py`: the three types, their sizes, `ui/app.yaml`, and the type of one screen.
- `uiw init --app desktop|web|mobile [--name NAME]`.
- `app_type` in a screen's `states.yaml`.
- `src/uiwright/frames.py` and `assets/frame.css`: window, browser bar and phone.
- 12 new kit components: menu_bar, toolbar, data_grid, status_bar (desktop); site_header, breadcrumbs, steps, pagination (web); nav_bar, tab_bar, list, sheet (mobile).
- `md:` and `lg:` utility classes.
- `ui/app.yaml` in the approval hash.

## Out of scope

- Checks, handoff and screenshots per type (INT-010); the sample and board (INT-011).
- Android frames, landscape, native rendering.

## Constraints

- A project with no app type builds the same pages as before.
- Offline, no new dependency; exit 3 leaves `ui/` unchanged.
- Tests that must not change: every test under `tests/security/`. Assertions that may change, and why: the count of starter components, because the kit grows from 12 to 24.

## Decisions made before starting

- Type set at `uiw init`, override per screen (agreed with Venkat December 21, 2026).
- One kit with components tagged by type (ADR-0006).

## Open questions

- None.

## Departures

- None.

## Tests first

| Test file | Case | Expected failure before the change |
|---|---|---|
| tests/unit/test_apps.py | init, override, no type, bad type, frames, breakpoints, hash | `ModuleNotFoundError: No module named 'uiwright.apps'` |
| tests/unit/test_kit.py | 24 components, each app component marked | import of `APP_COMPONENTS` fails |

## Done when

- [ ] `uiw init --app mobile` then `uiw build` gives screens in a phone frame; the same for desktop and web
- [ ] A screen's own `app_type` wins; a project with no type is unchanged
- [ ] Full gate green (`bash scripts/check.sh`)
- [ ] Red run saved in `evidence/red-run.md` and quoted in the report
- [ ] ARCHITECTURE, TEST_PLAN, intent ledger and CHANGELOG Unreleased updated in the same commit
