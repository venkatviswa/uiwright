# INT-004 gates

Command: `bash scripts/check.sh --no-audit` on December 20, 2026 (Linux, Python 3.14.6, uv 0.11.32). Exit code: 0.

| Gate | Result |
|---|---|
| uv lock --check | passed |
| ruff check | passed |
| ruff format --check | passed |
| mypy | passed |
| secrets scan | passed |
| pytest with coverage | passed |
| uv audit | not run: this sandbox cannot reach the vulnerability database (api.osv.dev refused by the network proxy) |

```text
All checks passed!
29 files already formatted
Success: no issues found in 26 source files
TOTAL                          871     47    252     29    92%
Required test coverage of 85.0% reached. Total coverage: 92.16%
============================== 82 passed in 3.14s ==============================
== all gates passed
```
