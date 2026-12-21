# INT-009 gates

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
54 files already formatted
Success: no issues found in 51 source files
TOTAL                         1523     67    396     38    94%
Required test coverage of 85.0% reached. Total coverage: 93.90%
============================= 166 passed in 12.30s =============================
== all gates passed
```
