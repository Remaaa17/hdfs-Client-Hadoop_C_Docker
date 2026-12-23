import { h, fill, api, act, button, head, num, bytes, count, waiting, span } from "./ui.js";
import { refresh } from "./main.js";
import { jobDialog } from "./compute.js";

const NS = "http://www.w3.org/2000/svg";
const s = (n, a = {}, ...k) => { const e = document.createElementNS(NS, n); for (const [i, v] of Object.entries(a)) if (v != null) e.setAttribute(i, v); e.append(...k.filter(x => x != null)); return e; };
const W = 156, H = 74;
// the live path is the upper line, the batch path the lower one
const AT = { producers: [20, 130], kafka: [226, 130], flink: [440, 40], influxdb: [650, 40], grafana: [860, 40], flume: [440, 220], hdfs: [650, 220], spark: [860, 220], airflow: [860, 330] };
const NAMES = { producers: "Bybit and Kraken", kafka: "Kafka", flink: "Flink", influxdb: "InfluxDB", grafana: "Grafana", flume: "Flume", hdfs: "HDFS", spark: "Spark", airflow: "Airflow" };
const LINKS = { producers: "overview", kafka: "kafka", flink: "flink", influxdb: "influxdb", grafana: "grafana", flume: "flume", hdfs: "hdfs/crypto", spark: "spark", airflow: "airflow" };
const WIRES = [["producers", "kafka"], ["kafka", "flink"], ["flink", "influxdb"], ["influxdb", "grafana"], ["kafka", "flume"], ["flume", "hdfs"], ["hdfs", "spark"], ["airflow", "spark"], ["spark", "influxdb"]];

function wire(a, b) {
  const [x1, y1] = AT[a], [x2, y2] = AT[b];
  if (a === "airflow") return `M${x1 + W / 2} ${y1}V${y2 + H}`;
  if (a === "spark") return `M${x1 + W / 2} ${y1}V${(y1 + y2 + H) / 2}H${x2 + W / 2}V${y2 + H}`;
  const X1 = x1 + W, Y1 = y1 + H / 2, Y2 = y2 + H / 2, m = (X1 + x2) / 2;
  return `M${X1} ${Y1}C${m} ${Y1} ${m} ${Y2} ${x2} ${Y2}`;
}
function words(id, p) {
  if (!p.ok) return /stopped/.test(p.note) ? "stopped" : /no container/.test(p.note) ? "no container" : id === "flink" && /no running job/.test(p.note) ? "no job is running" : id === "influxdb" && /last hour/.test(p.note) ? "no new results" : "problem";
  if (id === "kafka") { const r = [p.bybit.per_second, p.kraken.per_second]; return r.includes(null) ? "measuring the speed…" : num(r[0] + r[1]) + " trades per second"; }
  if (id === "flink") return count(p.jobs.length, "job") + " running";
  if (id === "influxdb") return "newest " + span(Math.max(0, (Date.now() - Date.parse(p.newest)) / 1000)) + " ago";
  if (id === "flume") return p.lag == null ? "running" : num(p.lag) + " waiting";
  if (id === "hdfs") return bytes(p.size) + ", " + num(p.files) + " files";
  return "running";
}
export async function pipeline(box, ctx) {
  const map = h("div.panel.map", waiting("Asking every tool. The first look takes about 10 seconds.")), notes = h("div.stack"), at = h("span.dim");
  const start = button("Start everything", async b => { const old = b.textContent; b.textContent = "Starting…"; await act(b, () => api("pipeline/start", {}), v => v.started.length ? `Started ${v.started.length} containers. Give them two minutes.` : "Every container was already running"); b.textContent = old; refresh().catch(() => { }); load(); }, "main");
  const verify = button("Check every part", async b => { const j = await act(b, () => api("pipeline/step/verify", {})); if (j) jobDialog(j, "Check every part"); });
  fill(box, head("Crypto pipeline", "Live trades from two exchanges. The upper line is live, the lower line is batch.", verify, start), map, notes, at);
  let busy = false;
  async function load() {
    if (busy) return;
    busy = true;
    try {
      const d = await api("pipeline");
      if (!ctx.alive()) return;
      const P = d.parts;
      fill(map, s("svg", { viewBox: "0 0 1036 424", role: "group", "aria-label": "Map of the pipeline" },
        ...WIRES.map(([a, b]) => s("path", { d: wire(a, b), class: "wire" + (P[a].ok && P[b].ok && !["airflow", "spark", "hdfs"].includes(a) ? " live" : "") })),
        ...Object.keys(AT).map(id => { const [x, y] = AT[id], p = P[id]; return s("a", { href: "#/" + LINKS[id], class: p.ok ? "ok" : "no" }, s("title", {}, p.note || NAMES[id]), s("rect", { x, y, width: W, height: H, rx: 4 }), s("text", { x: x + 14, y: y + 31, class: "big" }, NAMES[id]), s("text", { x: x + 14, y: y + 53, class: "small" }, words(id, p))); })));
      const k = P.kafka;
      fill(notes, k.ok && h("div.facts", h("span", "Bybit trades in Kafka ", h("b", num(k.bybit.messages))), h("span", "Kraken trades in Kafka ", h("b", num(k.kraken.messages)))),
        Object.entries(P).filter(([, p]) => !p.ok).map(([id, p]) => h("div.note.warn", h("b", NAMES[id] + ": "), p.note)), P.hdfs.small_files && h("div.note", `HDFS holds ${num(P.hdfs.files)} files under /crypto with an average of ${bytes(P.hdfs.average)}. Joining the small ones would make Spark start faster.`));
      at.textContent = "Checked at " + new Date(d.at * 1000).toLocaleTimeString("en-GB") + ". It checks again every 30 seconds.";
    } catch (e) { if (ctx.alive()) fill(map, h("div.note.bad", e.message)); }
    finally { busy = false; }
  }
  await load();
  if (ctx.alive()) { setTimeout(() => ctx.alive() && load(), 6000); ctx.every(30000, load); }
}
