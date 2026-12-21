// Runs the script of a built board against a small stand-in for a page, with no browser.
// Usage: node board_dom.js BOARD.html WIDTH   (prints JSON: what each view drew)
"use strict";
const fs = require("fs");
const vm = require("vm");

const html = fs.readFileSync(process.argv[2], "utf8");
const width = Number(process.argv[3]);
const data = html.match(/<script type="application\/json" id="uiw-data">([\s\S]*?)<\/script>/)[1];
const script = html.match(/<script>\s*(\(function[\s\S]*?)<\/script>\s*<\/body>/)[1];

class Node {
  constructor(tag) { this.tag = tag; this.attrs = {}; this.children = []; this.style = {}; this.on = {}; this.text = ""; }
  get className() { return this.attrs.class || ""; }
  set className(v) { this.attrs.class = v; }
  get textContent() { return this.text + this.children.map((c) => c.textContent).join(" "); }
  set textContent(v) { this.text = String(v); this.children = []; }
  get clientWidth() { return width - 40; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  addEventListener(k, f) { this.on[k] = f; }
  appendChild(c) { this.children.push(c); return c; }
  all(test) { return this.children.flatMap((c) => [...(test(c) ? [c] : []), ...c.all(test)]); }
  has(name) { return this.className.split(" ").includes(name); }
}
const byId = {};
const document = {
  getElementById: (id) => (byId[id] = byId[id] || new Node("div")),
  createElement: (tag) => new Node(tag),
  querySelectorAll: () => [],
  addEventListener: () => {},
};
byId["uiw-data"] = new Node("script");
byId["uiw-data"].textContent = data;
const window = { innerWidth: width, addEventListener: () => {} };
const context = { document, window, location: { protocol: "file:", hostname: "" }, JSON, Math, Object, Array, String };
vm.runInNewContext(script, context);

const board = window.flBoard;
const frames = (root) => root.all((n) => n.tag === "iframe").map((f) => [parseInt(f.style.width, 10), parseInt(f.style.height, 10)]);
const boxes = (root) => root.all((n) => n.has("frame-box")).map((b) => parseInt(b.style.width, 10));
const click = (root, label) => {
  const button = root.all((n) => n.tag === "button" && n.textContent.trim() === label)[0];
  if (!button) throw new Error("no button " + label);
  button.on.click({ stopPropagation() {} });
};
const grid = byId.grid;
const out = {
  grid: { frames: frames(grid), boxes: boxes(grid), text: grid.textContent, headings: grid.all((n) => n.tag === "h2").map((n) => n.textContent) },
  widthSwitch: !byId["width-seg"].has("hidden"),
  focus: {},
  play: [],
};
for (const screen of board.data.screens) {
  board.openFocus(screen.id);
  const view = byId["focus-overlay"];
  const drawn = { frames: frames(view), boxes: boxes(view) };
  if (view.all((n) => n.tag === "button" && n.textContent === "Full size").length) {
    click(view, "Full size");
    drawn.full = boxes(byId["focus-overlay"]);
    click(byId["focus-overlay"], "Fit");
  }
  out.focus[screen.id] = drawn;
}
board.data.flows.forEach((flow, i) => {
  board.play(i);
  flow.steps.forEach(() => click(byId["player-overlay"], "Next"));
  out.play.push({ text: byId["player-overlay"].textContent, frames: frames(byId["player-overlay"]) });
});
for (const view of ["flows", "kit"]) { board.ui.view = view; board.render(); }
out.kit = byId.kit.all((n) => n.has("kit-card")).length;
if (byId["app-seg"] && byId["app-seg"].children.length) {
  board.ui.view = "screens";
  board.render();
  click(byId["app-seg"], "Mobile");
  out.filtered = frames(grid);
}
process.stdout.write(JSON.stringify(out));
