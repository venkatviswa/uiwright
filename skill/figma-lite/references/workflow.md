# fl commands

Every command takes `--root PATH` (default: current folder) and `--json`. Exit codes: 0 done, 1 problems found, 2 usage error, 3 refused, 4 internal error.

| Command | What it does |
|---|---|
| `fl init` | Starter `ui/` folder: tokens (light and dark), 12 kit components, empty screens and flows |
| `fl build` | Tokens to `ui/build/tokens.css`, `utilities.css`, `tailwind.theme.js`, `theme-*.qss`, `tokens.py`; every screen state to `ui/build/screens/<id>/<state>.html` |
| `fl check [--screen ID]` | Raw colors, raw tags, inline styles, spacing off the scale, unknown components, tokens or classes, text below 4.5:1 contrast in any theme, broken flows, render errors |
| `fl board` | One self-contained `ui/build/board/index.html`: screens side by side by state, theme and width, focus view, flow player, kit gallery, comments |
| `fl serve [--port N]` | The board on 127.0.0.1 with a comments API, for reviewers on this machine |
| `fl comment add SCREEN TEXT [--author] [--state] [--target]` | Add a comment; also `list`, `reply SCREEN ID TEXT`, `resolve SCREEN ID` |
| `fl approve SCREEN --by NAME [--note]` | The UI-approved gate; refused while `fl check` has problems or comments are open |
| `fl status` | Each screen's states, problems, open comments and approval |
| `fl handoff [SCREEN]` | `ui/handoff/<id>.md` and `.json`; refused unless the approval is current |
| `fl screenshot [SCREEN] [--width desktop\|phone]` | PNG per state and theme; needs `uv sync --extra screenshots` and `uv run playwright install chromium` |

An approval stores a hash of the screen folder, `ui/kit`, `ui/tokens` and `ui/flows/flows.yaml`. Any change to them makes it stale.
