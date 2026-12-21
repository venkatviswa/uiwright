# Example: one import flow as a desktop, a web and a mobile app

The same DataLoader++ import step (map the fields, then load) drawn three times, so one board compares the three app types. Everything here is synthetic.

| Screens | App type | How the type is set |
|---|---|---|
| `web-map-fields`, `web-load-results` | Web app | The project's type, in `ui/app.yaml` |
| `desktop-map-fields`, `desktop-load-results` | Desktop app | `app_type: desktop` in the screen's `states.yaml` |
| `mobile-map-fields`, `mobile-load-results` | Mobile app | `app_type: mobile` in the screen's `states.yaml` |

The kit and tokens are not copied here; `uiw init` writes them. To build the board, from the repository root:

```bash
uv run uiw init --app web --name "DataLoader++" --root demo-run/app-types
cp -R examples/import-app-types/ui/. demo-run/app-types/ui/
uv run uiw check --root demo-run/app-types
uv run uiw board --root demo-run/app-types
open demo-run/app-types/ui/build/board/index.html
```

`tests/integration/test_app_types_example.py` runs the same steps.
