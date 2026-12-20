# INT-006 gates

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
41 files already formatted
Success: no issues found in 38 source files
TOTAL                           1414     70    376     41    93%
Required test coverage of 85.0% reached. Total coverage: 93.13%
============================= 116 passed in 4.58s ==============================
== all gates passed
```
