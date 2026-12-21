# ADR-0005: Rename Figma Lite to UIwright

- **Status:** Accepted
- **Date:** December 21, 2026
- **SPEC:** DEC-08, CLI-01, SKL-01

## Context

"Figma Lite" was a working name. It leans on another company's product name, which is a poor fit for a repo, a package or a skill that may be shared later. Venkat asked for a better name for the repo and the product. Screenwright was his first liking, but it is already used on PyPI, npm and GitHub.

## Decision

The product is UIwright. On December 21, 2026 the name was free as a GitHub repo name, a PyPI package and an npm package; trademarks were not checked.

- Package and project: `uiwright`; the command is `uiw`.
- Kit CSS classes and variables use the prefix `uiw-`; screen markup uses `data-uiw-component` and `data-uiw-id`.
- The skill folder and zip are `skill/uiwright/` and `dist/uiwright-skill.zip`; the data-folder override is `UIWRIGHT_DATA_DIR`.
- Closed intents INT-001 to INT-007 keep the old name in their text and evidence, as the record of what was built then.

## Consequences

- Anything made with the earlier build (a `ui/` folder using `fl-` classes or `data-fl-` attributes) needs those prefixes renamed; CHANGELOG has the upgrade note.
- Comparisons with the Figma product in SPEC stay, because they describe the product Figma, not this one.
- A trademark search is still due before any public release (DEC-08).
