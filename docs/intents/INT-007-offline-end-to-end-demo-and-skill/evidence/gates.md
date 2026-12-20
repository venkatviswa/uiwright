# INT-007 gates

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
51 files already formatted
Success: no issues found in 48 source files
TOTAL                           1415     67    378     40    93%
Required test coverage of 85.0% reached. Total coverage: 93.36%
============================= 134 passed in 6.58s ==============================
== all gates passed
```
