# INT-005 red run

Command: `uv run --locked pytest -q tests/unit/test_comments.py tests/unit/test_board.py tests/unit/test_server.py` before any board, comment or server code existed (December 20, 2026).

```text
E   ModuleNotFoundError: No module named 'figma_lite.comments'
E   ModuleNotFoundError: No module named 'figma_lite.board'
E   ModuleNotFoundError: No module named 'figma_lite.comments'
3 errors in 0.2s
```

All three files fail at import: there is no `figma_lite.comments`, `figma_lite.board` or `figma_lite.server` yet.
