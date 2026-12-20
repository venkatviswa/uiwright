# INT-005 board script check

The build sandbox has no browser, so the board's script was run in jsdom 24 (Node 22), installed in a scratch folder outside the repo. The project itself has no Node dependency.

Setup: a project with two screens (`first` with states empty and full, `second` with full), one flow (first → second via the `next` control) and one comment whose text is `<b>bold?</b> fine`; then `fl board`.

The script loaded the board from `file://`, clicked through it and printed:

```json
{
  "errors": [],
  "cards": 2,
  "stats": "2 screens, 3 states1 flowsfl check passed1 open comments",
  "mode": "Read-only file: run fl serve to comment",
  "firstSrcdocHasTheme": true,
  "afterThemeClick": "dark",
  "focusOpen": "overlay open",
  "focusComment": "<b>bold?</b> fine",
  "commentIsText": true,
  "focusAfterEsc": "overlay",
  "flows": 1,
  "playerCaption": "Step 1 of 1: click the outlined next on First",
  "playerSandbox": "allow-scripts",
  "playerHotspot": true,
  "playerEnd": "End of flow: Second",
  "kitCards": 12,
  "phoneWidth": "390px"
}
```

What this shows: no script errors; both cards render; the theme switch rewrites the preview to `data-theme="dark"`; Open shows the focus view and Escape closes it; the comment's markup shows as text; the flow player outlines the `next` control in a frame that may run only the hotspot script, and Next reaches the end of the flow; the kit gallery has all 12 components; the phone width sets the preview to 390 px.

jsdom does not lay out or paint, so this does not show how the board looks. See the demo evidence for that.
