# INT-001 red run

Command: `uv run --locked pytest -q --tb=line tests/unit/test_cli_contract.py`, before `cli.py`, `errors.py` and `result.py` existed (December 20, 2026).

```text
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/unit/test_cli_contract.py:8: in <module>
    from figma_lite import __version__
E   ImportError: cannot import name '__version__' from 'figma_lite' (/home/claude/figma-lite/src/figma_lite/__init__.py)
=========================== short test summary info ============================
ERROR tests/unit/test_cli_contract.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.07s
```

Fails for the expected reason: the package has no version, CLI or error types yet.
