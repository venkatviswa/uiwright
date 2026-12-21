# ADR-0006: App type is an input, set per project with a per-screen override

- **Status:** Accepted
- **Date:** December 21, 2026
- **SPEC:** APP-01, APP-02, APP-03, KIT-02, CHK-06, HND-02; settles DEC-01

## Context

Venkat wants mockups for three kinds of app: desktop, web and mobile, with the kind given as an input. The first build drew every screen the same way (a bare page at 1280 or 390 wide), so a desktop tool, a website and a phone app could not be told apart, and nothing checked the things that differ between them.

Options for the input: a flag on every command, a field per screen only, or a project setting. Options for the kit: one kit folder per type, or one kit whose components say which types they suit.

## Decision

- The app type is `desktop`, `web` or `mobile`. `uiw init --app TYPE` writes it to `ui/app.yaml` with the app's name. A screen that differs sets `app_type:` in its own `states.yaml`; that wins over the project.
- **No type set means today's behaviour.** `uiw init` without `--app`, and every project made before this, keeps the bare page, both widths, the same checks and the same handoff.
- The renderer draws the frame, not the screen: a desktop window with a title bar at 1280 by 800; a browser bar at laptop 1280, tablet 820 and phone 390; a phone at 390 by 844 with safe areas of 47 above and 34 below. The frame is UIwright's own and is marked `aria-hidden`; the screen's source holds only the app's own content.
- One kit. A component in `kit.yaml` may carry `apps: [...]`; without it, it suits every type. That keeps a per-screen override working with no second kit to copy, and lets a project change the list for its own components.
- Web screens get `md:` (768 and up) and `lg:` (1024 and up) versions of the utility classes, with Tailwind's names and widths. They are refused on desktop and mobile screens, which have one size. This extends ADR-0002, which had no variants.
- Tap targets are read from the kit's `min-height` rules, not measured in a browser, so `uiw check` stays offline and needs no Chromium.
- Mockups stay HTML for all three. Desktop hands off to PySide6 and Qt stylesheets, web to HTML and Tailwind, mobile to SwiftUI notes with color values per theme. Native rendering stays out.

## Consequences

- `ui/app.yaml` is part of the approval hash when it exists, so changing the type makes approvals stale. Projects without the file keep their current approvals.
- An existing project that wants a type needs the new kit components too; the CHANGELOG upgrade note says how to copy them.
- The checks cannot see overflow or real rendered sizes. A person still looks at the board.
- A phone kind other than the one drawn (Android, small phones) needs a new size later.
