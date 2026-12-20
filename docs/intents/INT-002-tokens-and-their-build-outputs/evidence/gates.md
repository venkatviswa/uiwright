# INT-002 gates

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
20 files already formatted
Success: no issues found in 17 source files
TOTAL                          403     35     92      9    90%
Required test coverage of 85.0% reached. Total coverage: 89.90%
============================== 29 passed in 0.34s ==============================
== all gates passed
```
