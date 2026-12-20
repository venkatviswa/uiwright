# Review standard

How to review a change in this project, whether the reviewer is a person or an agent. Evidence before opinions: quote the line, the test or the output behind each finding.

## Three passes

Read the diff three times and tag each finding with its pass:

- **[Bugs]**: logic errors, broken edge cases, regressions, a test that can't fail.
- **[Security]**: injection, missing checks on input, secrets or customer data in code, logs, output or fixtures, a live call where a fake belongs.
- **[Spec]**: the change matches the intent's Scope, Out of scope, Constraints and Files that change, the SPEC IDs it names, and the rules in CLAUDE.md §4.

## What Important means

Mark a finding Important only when it would break behavior, leak data or break a rule in CLAUDE.md §4. Everything else, style and naming included, is a nit.

## Keep it short

Report at most five nits; give the rest as a count. Skip anything the gate already enforces (formatting, lint, types, coverage) and generated files.

## Rounds

Record each review round in the intent's `evidence/review-findings.md`:

- At most three rounds. If a fourth seems needed, stop and go back to the intent: rounds that keep finding more mean the approach is wrong, not that the review is working.
- After the first round, review only the diff since the last one, and don't report a finding again.
- Report a defect that shows up in several places once, as one finding.
- The author answers every finding when the round closes: fixed, wrong, intentional (say where that is recorded) or no-impact.
- Tag a finding in code the intent didn't introduce as Pre-existing. It doesn't block, but someone decides about it; a security defect blocks whoever introduced it.
- A kind of finding seen in two intents becomes a rule in CLAUDE.md §4, a lint rule or a line here, so it can't come back a third time.

## Sensitive paths

Some files steer the agent or the gates. A change to one must be planned: the intent names it exactly in Files that change or Departures, never through a folder or a glob, and `docs/` being always allowed doesn't cover this file. The scope check (`scripts/ain/check_scope.py` and `ain close-intent`) blocks otherwise.

Built in: `CLAUDE.md`, `AGENTS.md`, `docs/REVIEW.md`, `.claude/`, `.github/workflows/`, `scripts/ain/`, `.secretsignore`. Add your own lines to the block below: one path, `folder/` or glob each. Start a line with `!` to drop a built-in one. The check reads this block as it was before the change under review, so a change can't shorten the list that judges it.

```
# For example:
# infra/
# !AGENTS.md
```

## The person who approves

Findings inform the owner; they don't approve or block a change on their own. The owner answers two questions before merging or releasing:

1. Is this the change the intent planned?
2. Is the risk acceptable?

Read line by line only where a mistake would be costly: security, data handling, money, anything that writes to a live system.

---

Adapted from `REVIEW.md` in github.com/bashebr/ai-native-sdlc (MIT License, Copyright (c) 2026 AI-Native SDLC contributors). The Rounds and Sensitive paths sections and the findings log are adapted from github.com/ghiaog123/ai-native-sdlc (MIT License, Copyright (c) 2026 Hieuvu7; license text in `docs/LICENSE-ai-native-sdlc-ghiaog123`). ain-kit keeps this file current on `ain init --update`; delete it to stop using it.
