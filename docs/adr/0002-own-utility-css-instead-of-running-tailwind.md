# ADR-0002: Own utility CSS instead of running Tailwind

- **Status:** Accepted
- **Date:** December 20, 2026
- **SPEC:** TOK-02, CON-04, DEC-12

## Context

The spec draft styles screens with Tailwind classes driven by the tokens. Running Tailwind needs Node and the Tailwind CLI, which means a second toolchain, a package download on first use, and a build step that a Python-only team has to keep working. The demo has to run with no network, and the tool should stay a single `uv` project.

What screens actually use is a small set: semantic colors (background, text, border), the spacing scale, radii, font sizes and weights, and a few layout helpers (flex, grid, widths).

## Decision

`uiw build` writes its own `ui/build/utilities.css` from the tokens, using Tailwind's class names for that small set (`bg-surface`, `text-fg-muted`, `p-4`, `gap-2`, `rounded-md`, `text-sm`, `flex`). Every value is a `var(--uiw-…)` reference to `tokens.css`, so switching `data-theme` re-themes a screen with no rebuild.

`uiw build` also writes `ui/build/tailwind.theme.js`, so a web app that does run Tailwind gets the same names and values.

`uiw check` treats a class that is not in the generated set as a problem, which keeps screens on the tokens.

## Consequences

- No Node, no Tailwind download, works offline, one toolchain.
- Screens can only use what `utilities.css` defines. New layout needs either a kit component or a new entry in `uiwright.outputs.LAYOUT`.
- Class names match Tailwind, so moving a screen into a Tailwind app later means loading the generated theme, not rewriting markup.
- Tailwind features we do not copy (variants such as `hover:` and `md:`, arbitrary values) are not available in screens. Kit components carry their own hover and focus styles.
