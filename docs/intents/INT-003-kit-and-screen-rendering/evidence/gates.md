# INT-003 gates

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
24 files already formatted
Success: no issues found in 21 source files
TOTAL                          560     31    124     19    92%
Required test coverage of 85.0% reached. Total coverage: 92.40%
============================== 55 passed in 1.52s ==============================
== all gates passed
```
