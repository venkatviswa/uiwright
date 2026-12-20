# Board and server checks on the demo output

No real browser could run in the build sandbox (no Chromium installed, and downloading one was not allowed), so nothing here is a screenshot. The board's own script was run in jsdom 24 (Node 22) from a scratch folder outside the repo, against the final board from `scripts/demo.py`.

## jsdom run on `demo-run/board.html`

```json
{
  "stats": [
    "3 screens, 9 states",
    "1 flow",
    "fl check passed",
    "0 open comments"
  ],
  "cards": [
    {
      "title": "Choose a file",
      "badges": [
        "check passed",
        "UI approved"
      ]
    },
    {
      "title": "Load results",
      "badges": [
        "check passed",
        "UI approved"
      ]
    },
    {
      "title": "Map fields",
      "badges": [
        "check passed",
        "UI approved"
      ]
    }
  ],
  "focusText": "Load resultsload-resultsloadingfullerrorcheck passedUI approvedClosePurposeShow what was written to Salesforce and which rows failed, so the person can fix and retry.fl checkNo problems in any state or theme.CommentsPriya (reviewer)2026-12-20 20:19:25 UTCfullresolvedShow how many rows loaded and failed before the table, so nobody has to count.Claude: Added loaded and failed counts above the table, with a Needs fixing badge.This board was opened as a file, so comments are read-only. Run fl serve and open the address it prints to add, reply to and resolve comments, or use fl comment add.",
  "playerCaption": "Step 1 of 2: The file reads cleanly, so Next opens the mapping.",
  "hotspotOnNextMap": true,
  "errors": []
}
```

What it shows: no script errors; three cards, each with "check passed" and "UI approved"; the results screen's focus view shows the purpose, the clean check and the resolved comment with Claude's reply as text; the import flow player opens with the `next-map` control outlined.

The general board script check from INT-005 (theme switch, Escape, kit gallery of 12, phone width 390px) also passed on this board.

## `fl serve` on a copy of the demo project

Started with `uv run fl serve --root <copy>/project --port 8765`, probed with curl on this machine, then stopped.

| Request | Result |
|---|---|
| GET / | 200, the board |
| GET /api/comments | 200, the resolved comment and its reply |
| POST add on map-fields, JSON | 200, "Added c1 on map-fields" |
| POST with Origin https://evil.example | 403 "fl serve only answers requests from this machine" |
| POST with Content-Type text/plain | 415 "send application/json" |
| GET with Host evil.example | 403 |

After the POST, `fl comment list` showed the new open comment and `fl approve map-fields` exited 3: "map-fields has 1 open comment (c1); resolve it first".

## Not checked

- How the board looks: layout, colors and spacing in a real browser, in either theme. The first look is on a Mac (README, "Run the demo on a Mac").
- `fl screenshot` with real Playwright and Chromium.
