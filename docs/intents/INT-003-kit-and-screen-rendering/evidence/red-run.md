# INT-003 red run

Command: `uv run --locked pytest -q tests/unit/test_kit.py tests/unit/test_render.py` before any kit or render code existed (December 20, 2026).

```text
==================================== ERRORS ====================================
___________________ ERROR collecting tests/unit/test_kit.py ____________________
E   ModuleNotFoundError: No module named 'figma_lite.kit'
__________________ ERROR collecting tests/unit/test_render.py __________________
E   ModuleNotFoundError: No module named 'figma_lite.render'
ERROR tests/unit/test_kit.py
ERROR tests/unit/test_render.py
2 errors in 0.18s
```

Both files fail at import: there is no `figma_lite.kit` or `figma_lite.render` yet, and the starter has no kit.
