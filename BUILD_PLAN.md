# Build plan

All releases in build order. Source of truth for scope: [SPEC](docs/SPEC.md).

**How to use it.** An intent is one step-sized unit of build work: one or two days part-time, one commit (or a and b sub-steps), ending at a concrete done-when. Work them in order. `ain new-intent` makes an intent's folder `docs/intents/INT-NNN-slug/` from `docs/intents/_template/` and its row in `docs/delivery/intent-ledger.md`. A new idea goes to `docs/intents/BACKLOG.md`, not here.

Each release is a `### X.Y.Z Name` heading followed by one table with the columns below. `ain` reads these tables, so keep their shape.

### 0.1.0 Offline demo

Branch `build/0.1.0-offline-demo`. From a plain-language ask to a handoff file, offline, on a synthetic DataLoader++ import flow.

| Intent | What | SPEC | Done when |
|---|---|---|---|
| INT-001 | Repo skeleton and gates | CLI-01, CON-01, CON-03 | `uv run uiw --help` works; `scripts/check.sh` runs every gate in TEST_PLAN §3 and fails on any one; socket guard and temporary HOME fixtures in place. |
| INT-002 | Tokens and their build outputs | TOK-01, TOK-02, CLI-02 | `uiw init` writes the starter `ui/`; `uiw build` writes tokens.css, utilities.css, tailwind.theme.js, two QSS files and tokens.py; bad aliases and cycles exit 3 with the token path. |
| INT-003 | Kit and screen rendering | KIT-01, SCR-01, SCR-02 | 12 kit macros listed in kit.yaml; every screen renders in every state to standalone HTML with `data-uiw-component` marks. |
| INT-004 | uiw check | CHK-01, CHK-02, CHK-03, CHK-04, CHK-05, FLW-01 | Each rule has a failing fixture and a passing one; problems carry file, line, rule and fix; exit 1 on problems. |
| INT-005 | Board, flows and comments | BRD-01, BRD-02, BRD-03 | One self-contained board file; flows play; comments add, reply and resolve through the CLI and through `uiw serve` on 127.0.0.1. |
| INT-006 | UI-approved gate and handoff | GATE-01, HND-01, SHOT-01 | Approval refuses with problems or open comments and goes stale on any source change; handoff md and json written only for a current approval. |
| INT-007 | Offline end-to-end demo and skill | DEMO-01, SKL-01, AC-01, AC-02, AC-05 | `uv run python scripts/demo.py` runs the example from ask to handoff with the network blocked; transcript saved; skill zip builds. |
| INT-008 | Rename to UIwright | CLI-01, SKL-01 | Package, CLI (`uiw`), docs, board, handoff and skill zip carry the new name; full gate and the demo pass. |
| INT-009 | App type as an input, with a frame and kit for each | APP-01, APP-02, APP-03, KIT-02, CLI-02 | `uiw init --app desktop\|web\|mobile` draws screens in that app's frame; a screen can override it; a project with no type is unchanged. |
| INT-010 | Checks, handoff and screenshots per app type | CHK-06, HND-02, SHOT-01, TOK-02 | Each app type has rules with a failing and a passing case; handoff names what to build with for that type. |
| INT-011 | A sample of each app type and a board that shows them | BRD-01, BRD-05, DEMO-02 | One board shows a desktop, a web and a mobile mockup and reads well on a phone. |

The 0.2.0 pilot and later releases are in SPEC §2 and §6. The open decisions in SPEC §7.1 were settled on December 26, 2026 (ADR-0007); the 0.2.0 intents are drafted here next, starting from the pilot on the DataLoader++ Load Advisor Impact card.

## Known issues

Add one line per issue under the release that will fix it. Remove the line in the commit that fixes it.

### Before any release

- A trademark search on the name UIwright is due before any release (DEC-08, ADR-0005).

### Before 0.2.0

- Screenshots were not taken with a real browser in the build sandbox (no Chromium could run there); `uiw screenshot` is tested for its "Playwright not installed" path and against a stand-in for Playwright. First real run is on a Mac.
- `uv audit` was not run in the build sandbox (the vulnerability database was unreachable); run `bash scripts/check.sh` once online.
- Tailwind is not run; screens use uiw's own utility classes (ADR-0002). Projects that already use Tailwind take `tailwind.theme.js`.
