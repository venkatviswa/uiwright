# ADR-0007: Owner decisions for 0.2.0: local board, owner review, DataLoader++ Impact card pilot

- **Status:** Accepted
- **Date:** December 26, 2026
- **SPEC:** §2, §6, §7.1; settles DEC-02, DEC-03, DEC-04, DEC-05, DEC-06, DEC-07, DEC-09 and confirms DEC-10

## Context

The spec draft ended with ten open questions (SPEC §7.1). The 0.1.0 demo needed an answer to each, so it ran on proposed defaults and left the questions open for the owner. DEC-01 (app types, ADR-0006) and DEC-08 (name and license, ADR-0005) were settled on December 21, 2026. The 0.2.0 pilot could not be planned until the rest were.

The demo's pilot default, the DataLoader++ import screens, no longer fits: the synthetic import flow is already the demo example, and the next candidate the spec draft named, the DataLoader++ privacy screens, was built on December 26, 2026.

## Decision

Venkat accepted the proposed answers on December 26, 2026:

- **DEC-02 Board:** a local file, the self-contained board of ADR-0004, with `uiw serve` on 127.0.0.1 for comments. A shareable claude.ai Design canvas is a later option if others review.
- **DEC-03 Reviewers:** only the owner for now. Reviewers who comment without git would need a hosted board sooner; that is not planned.
- **DEC-04 Shape:** a separate tool, this repo's `uiw` CLI, scaffolded and run with ain-kit rather than built into it.
- **DEC-05 Language:** Python 3.14.
- **DEC-06 Kit format:** Jinja macros that render plain HTML.
- **DEC-07 Pilot:** the Load Advisor Impact card planned for DataLoader++ 0.7.
- **DEC-09 Penpot:** not used. Import from Penpot or Figma stays on the Later list.
- **DEC-10 Company Claude:** confirmed: the skill ships as an uploadable zip.

## Consequences

- 0.2.0 needs no hosted service, accounts or network: the board, comments and approval stay on the owner's machine. BRD-04 (PDF export) remains the way to show a board to someone without the repo.
- The pilot is a desktop screen (PySide6), so it tests the desktop frame, the Qt stylesheets and the handoff to PySide6 before 0.3.0 adds a real Qt render.
- The pilot's screen has to follow DataLoader++'s existing look; its four skins become UIwright themes or the pilot uses a subset.
- The 0.2.0 intents can now be drafted in BUILD_PLAN.md, starting from the pilot.
- DEC-08's trademark search is still due before any release; it is tracked in BUILD_PLAN.md "Known issues".
