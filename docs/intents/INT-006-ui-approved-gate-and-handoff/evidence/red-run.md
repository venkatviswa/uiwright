# INT-006 red run

Command: `uv run --locked pytest -q tests/unit/test_gate.py tests/unit/test_handoff.py tests/unit/test_screenshot.py` before any gate, handoff or screenshot code existed (December 20, 2026).

```text
E   ModuleNotFoundError: No module named 'figma_lite.gate'
E   ModuleNotFoundError: No module named 'figma_lite.gate'
E   ModuleNotFoundError: No module named 'figma_lite.screenshot'
3 errors in 0.2s
```

All three files fail at import: there is no `figma_lite.gate`, `figma_lite.handoff` or `figma_lite.screenshot` yet.
