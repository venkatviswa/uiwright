# INT-004 red run

Command: `uv run --locked pytest -q tests/unit/test_lint.py` before any check code existed (December 20, 2026).

```text
E   ModuleNotFoundError: No module named 'figma_lite.contrast'
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.07s
```

The test file fails at import: there is no `figma_lite.contrast`, `figma_lite.lint` or `figma_lite.flows` yet.
