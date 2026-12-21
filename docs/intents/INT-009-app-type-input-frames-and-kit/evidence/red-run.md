# INT-009 red run

Command: `uv run --locked pytest -q tests/unit/test_apps.py tests/unit/test_kit.py` before any app type code existed (December 21, 2026).

```text
E   ModuleNotFoundError: No module named 'uiwright.apps'
E   ImportError: cannot import name 'APP_COMPONENTS' from 'uiwright.kit'
2 errors in 0.21s
```

Both files fail at import: there is no `uiwright.apps` module and the kit has no per-app components yet.
