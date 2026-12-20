# ADR-0003: Recorded Claude drafts in the offline demo

- **Status:** Accepted
- **Date:** December 20, 2026
- **SPEC:** DEMO-01, AC-01, AC-02, DEC-11

## Context

The demo has to run end to end with no network, on a laptop or in CI, and give the same result every time. In real use Claude writes the screen files from a plain-language ask, which needs a model call over the network and gives different words each run. The part that Figma Lite itself owns starts once the files exist: check, fix, board, comments, approval and handoff.

## Decision

The demo ships Claude's drafts as recorded files in `examples/import-flow/drafts/`: v1 (the first draft, with two planted mistakes so `fl check` has something to catch), v2 (the fix made from `fl check`'s output) and v3 (the revision made after the reviewer's comment). `scripts/demo.py` copies each draft into the project at the point Claude would have written it and labels it "recorded" in the transcript. Every other step runs the real `fl` command.

The skill in `skill/figma-lite/` is what makes Claude write the same kind of files live.

## Consequences

- The demo runs offline and is a deterministic integration test (`tests/integration/test_demo.py`).
- The demo does not show how good Claude's own first draft is; that is judged by using the skill on a real ask.
- When the kit or the lint rules change, the recorded drafts may need updating; the integration test fails first.
