# INT-007 red run

Honest note on order: `scripts/demo.py` was first written and run by hand while the example drafts were being shaped, before `tests/integration/test_demo.py` existed. To show the tests fail without the work, this run was taken with `scripts/demo.py`, `scripts/build_skill_zip.py` and `skill/` moved out of the tree; they were then put back unchanged.

```text
$ uv run --locked pytest -q tests/integration
E   FileNotFoundError: [Errno 2] No such file or directory: '/home/claude/figma-lite/scripts/build_skill_zip.py'
=========================== short test summary info ============================
ERROR tests/integration/test_demo.py - FileNotFoundError: [Errno 2] No such f...
ERROR tests/integration/test_skill.py - FileNotFoundError: [Errno 2] No such ...
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
2 errors in 0.14s
```

The security tests in `tests/security/` were written against code that already existed (INT-002 to INT-006) and passed on first run; they guard rules those intents built.
