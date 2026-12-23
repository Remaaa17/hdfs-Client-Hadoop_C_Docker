import { h, fill, api, act, button, head, grid, waiting, store, num } from "./ui.js";

export async function grafana(box, ctx) {
  const g = await api("grafana");
  if (!ctx.alive()) return;
  fill(box, head("Grafana", "Dashboards open in their own tab. The login is in the crypto project's .env file.", g.web && h("a.button", { href: g.web, target: "_blank", rel: "noopener" }, "Open Grafana")),
    !g.running && ctx.problem({ message: "Grafana is not running.", status: 409 }),
    h("div.panel", g.dashboards.length ? g.dashboards.map(d => h("div.tool", { style: "grid-template-columns:minmax(0,1fr) auto" }, h("div", h("b", d.title), h("div.dim", d.about || `${d.panels} panels`)), d.url ? h("a.button", { href: d.url, target: "_blank", rel: "noopener" }, "Open") : h("span"))) : h("div.empty", "No dashboard files were found in BigDataP/grafana.")));
}

export async function influx(box, ctx) {
  const bucket = h("select", { ariaLabel: "Bucket" }), names = h("div", waiting("Loading…")), out = h("div.stack");
  const text = h("textarea", { rows: 7, spellcheck: false, ariaLabel: "Flux query", value: store("flux") || "", placeholder: "Choose a measurement on the left, or write Flux here. Ctrl+Enter runs it.", onkeydown: e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); } } });
  const go = button("Run", () => run(), "main");
  fill(box, head("InfluxDB", "The live numbers from Flink and the results from Spark."), h("div.split", h("div.panel.pad.stack", h("label.field", "Bucket", bucket), h("h3", "Measurements"), names), h("div.stack", text, h("div.row", go), out)));
  async function run() {
    store("flux", text.value); fill(out, waiting("Asking InfluxDB…"));
    const r = await act(go, () => api("influx/query", { query: text.value }));
    if (ctx.alive()) fill(out, r && [chart(r), h("div.panel", grid(r, "influx"))]);
  }
  async function measurements() {
    fill(names, waiting("Loading…"));
    try { const m = await api("influx/measurements?bucket=" + encodeURIComponent(bucket.value)); fill(names, m.length ? m.map(x => h("div", button(x, () => { text.value = `from(bucket: ${JSON.stringify(bucket.value)})\n  |> range(start: -1h)\n  |> filter(fn: (r) => r._measurement == ${JSON.stringify(x)})\n  |> sort(columns: ["_time"], desc: true)\n  |> limit(n: 50)\n  |> group()\n  |> sort(columns: ["_time"], desc: true)`; run(); }, "link"))) : h("p.dim", "Nothing in the last 30 days.")); }
    catch (e) { fill(names, h("div.note.bad", e.message)); }
  }
  bucket.onchange = measurements;
  const all = await api("influx/buckets");
  if (!ctx.alive()) return;
  fill(bucket, all.map(b => h("option", { selected: b === "crypto-realtime" }, b)));
  await measurements();
}

// One line, only when the result is a single series; anything else would mix units on one scale
function chart({ columns, rows }) {
  const t = columns.indexOf("_time"), v = columns.indexOf("_value");
  const extra = columns.map((c, i) => [c, i]).filter(([c]) => !["_time", "_value", "_start", "_stop"].includes(c));
  if (t < 0 || v < 0 || rows.length < 3 || extra.some(([, i]) => rows.some(r => r[i] !== rows[0][i]))) return null;
  const p = rows.map(r => [Date.parse(r[t]), +r[v]]).filter(([a, b]) => isFinite(a) && isFinite(b)).sort((a, b) => a[0] - b[0]);
  if (p.length < 3) return null;
  const xs = p.map(a => a[0]), ys = p.map(a => a[1]), x0 = xs[0], x1 = xs.at(-1) || 1, lo = Math.min(...ys), hi = Math.max(...ys), W = 800, H = 180;
  const X = x => 80 + (x - x0) / (x1 - x0 || 1) * (W - 90), Y = y => H - 24 - (y - lo) / (hi - lo || 1) * (H - 40);
  const s = (n, a, ...k) => { const e = document.createElementNS("http://www.w3.org/2000/svg", n); for (const i in a) e.setAttribute(i, a[i]); e.append(...k); return e; };
  const time = x => new Date(x).toLocaleTimeString("en-GB"), label = (x, y, text, anchor = "start") => s("text", { x, y, "font-size": 12, fill: "var(--dim)", "text-anchor": anchor }, text);
  return h("div.panel.pad", s("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `From ${num(lo)} to ${num(hi)}` }, s("line", { x1: 80, x2: W - 10, y1: H - 24, y2: H - 24, stroke: "var(--line)" }), s("path", { d: "M" + p.map(([a, b]) => X(a).toFixed(1) + " " + Y(b).toFixed(1)).join("L"), fill: "none", stroke: "var(--act)", "stroke-width": 2 }),
    label(72, Y(hi) + 4, hi.toLocaleString("en-US"), "end"), hi !== lo ? label(72, Y(lo) + 4, lo.toLocaleString("en-US"), "end") : "", label(80, H - 6, time(x0)), label(W - 10, H - 6, time(x1), "end")));
}
