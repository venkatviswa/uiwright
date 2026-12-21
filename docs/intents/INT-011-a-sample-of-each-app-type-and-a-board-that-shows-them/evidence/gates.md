# INT-011 gates

Command: `bash scripts/check.sh --no-audit` on December 21, 2026 (Linux, Python 3.14.6). Exit code: 0.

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
60 files already formatted
Success: no issues found in 57 source files
TOTAL                         1714     67    468     39    95%
Required test coverage of 85.0% reached. Total coverage: 94.59%
============================= 202 passed in 17.50s =============================
== all gates passed
```
