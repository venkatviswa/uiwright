# uiw commands

Every command takes `--root PATH` (default: current folder) and `--json`. Exit codes: 0 done, 1 problems found, 2 usage error, 3 refused, 4 internal error.

| Command | What it does |
|---|---|
| `uiw init [--app desktop\|web\|mobile] [--name NAME]` | Starter `ui/` folder: tokens (light and dark), 24 kit components (12 shared, 4 each for desktop, web and mobile), empty screens and flows |
| `uiw build` | Tokens to `ui/build/tokens.css`, `utilities.css`, `tailwind.theme.js`, `theme-*.qss`, `tokens.py`; every screen state to `ui/build/screens/<id>/<state>.html` |
| `uiw check [--screen ID]` | Raw colors, raw tags, inline styles, spacing off the scale, unknown components, tokens or classes, text below 4.5:1 contrast in any theme, broken flows, render errors, and the rules of the screen's app type (below) |
| `uiw board` | One self-contained `ui/build/board/index.html`: screens side by side by state and theme, grouped by app type in their frames (web at laptop, tablet and phone size), focus view, flow player, kit gallery, comments |
| `uiw serve [--port N]` | The board on 127.0.0.1 with a comments API, for reviewers on this machine |
| `uiw comment add SCREEN TEXT [--author] [--state] [--target]` | Add a comment; also `list`, `reply SCREEN ID TEXT`, `resolve SCREEN ID` |
| `uiw approve SCREEN --by NAME [--note]` | The UI-approved gate; refused while `uiw check` has problems or comments are open |
| `uiw status` | Each screen's states, problems, open comments and approval |
| `uiw handoff [SCREEN]` | `ui/handoff/<id>.md` and `.json`; refused unless the approval is current |
| `uiw screenshot [SCREEN] [--width desktop\|phone]` | PNG per state and theme at the app type's sizes (web: laptop, tablet and phone); `--width` is for screens with no app type; needs `uv sync --extra screenshots` and `uv run playwright install chromium` |

An approval stores a hash of the screen folder, `ui/kit`, `ui/tokens` and `ui/flows/flows.yaml`. Any change to them makes it stale.

## Rules each app type adds to `uiw check`

| Type | Rules |
|---|---|
| All three | `app-component`: no component made for another type. `md:` and `lg:` classes only on web screens |
| Desktop | `menu-bar`: a menu bar |
| Web | `breakpoint`: columns and the nav rail fold on a phone. `page-heading`: one main heading |
| Mobile | `tap-target`: everything tappable at least 44 high. `tab-bar`: 2 to 5 places. `safe-area`: nothing fixed over the safe areas |
