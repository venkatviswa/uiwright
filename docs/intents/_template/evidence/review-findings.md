# INT-NNN review findings

Reviewer: <person or agent>. Round cap: 3.

The review's memory for this intent, following `docs/REVIEW.md` "Rounds". Add a round at the end; never rewrite an earlier one. Write each finding on one line as `file:line — severity — what fails — the fix — Response: ...`. Severity is Important, Nit or Pre-existing. The author sets the response when the round closes: fixed, wrong, intentional (say where that is recorded) or no-impact. `ain close-intent` blocks while a finding says `Response: pending` or a fourth round exists. Delete this file if the intent had no review.

<!--
## Round 1 — Code — <commit reviewed>

Passes: [Bugs], [Security], [Spec]. Scope: the whole change.

`src/package/module.py:42 — Important — an empty file raises IndexError — return no rows — Response: fixed`

## Round 2 — Code — <commit reviewed>

Scope: the diff since round 1 only. Already reported, not repeated: 1.

`src/package/module.py:57 — Nit — the loop variable is named x — call it row — Response: no-impact`
-->

## Pre-existing

Findings in code this intent didn't introduce. They don't block the close, but each needs a decision. A security defect still blocks, whoever introduced it.

| Finding | Where | Decision (fix now, backlog entry, or accepted and why) |
|---|---|---|

## Recurring

A kind of finding seen in two intents is turned into something that stops the third: a rule in CLAUDE.md §4, a lint rule or a line in `docs/REVIEW.md`.

| Kind of finding | Intents seen in | Encoded as |
|---|---|---|

---

Adapted from `templates/review-findings.md` in github.com/ghiaog123/ai-native-sdlc (MIT License, Copyright (c) 2026 Hieuvu7; license text in `docs/LICENSE-ai-native-sdlc-ghiaog123`).
