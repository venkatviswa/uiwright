# INT-002 red run

Command: `uv run --locked pytest -q --tb=line tests/unit/test_init.py tests/unit/test_tokens.py tests/unit/test_outputs.py`, before `init.py`, `project.py`, `tokens.py`, `outputs.py` and `build.py` existed (December 20, 2026).

```text
/root/.local/share/uv/python/cpython-3.14.6-linux-x86_64-gnu/lib/python3.14/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/unit/test_outputs.py:6: in <module>
    from figma_lite.build import build_tokens
E   ModuleNotFoundError: No module named 'figma_lite.build'
=========================== short test summary info ============================
ERROR tests/unit/test_init.py
ERROR tests/unit/test_tokens.py
ERROR tests/unit/test_outputs.py
!!!!!!!!!!!!!!!!!!! Interrupted: 3 errors during collection !!!!!!!!!!!!!!!!!!!!
3 errors in 0.09s
```

Fails for the expected reason: none of the modules exist yet.
