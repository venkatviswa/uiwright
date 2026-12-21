# INT-008 red run

Run after the tests were renamed to import `uiwright` and call `uiw`, before the package itself was renamed. Command: `uv run pytest -q tests`.

```
ImportError while importing test module '/home/claude/figma-lite/tests/integration/test_demo.py'.
E   ModuleNotFoundError: No module named 'uiwright'
...
ERROR tests/unit/test_lint.py
ERROR tests/unit/test_outputs.py
ERROR tests/unit/test_render.py
ERROR tests/unit/test_screenshot.py
ERROR tests/unit/test_server.py
ERROR tests/unit/test_tokens.py
!!!!!!!!!!!!!!!!!!! Interrupted: 18 errors during collection !!!!!!!!!!!!!!!!!!!
18 errors in 0.69s
```

Every test module failed to import for the expected reason: the package `uiwright` did not exist yet.
