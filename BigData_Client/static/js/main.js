import { h, fill, api, act, button, toast, waiting, store, sleep } from "./ui.js";
import { overview, activity } from "./overview.js";
import { files, trash } from "./hdfs.js";
import { hive, sparkSql } from "./sql.js";
import { hbase } from "./hbase.js";
import { topics, groups } from "./kafka.js";
import { flink, flume, spark, yarn, airflow } from "./compute.js";
import { grafana, influx } from "./dashboards.js";
import { learn, commands } from "./learn.js";
import { terminals } from "./terminal.js";

// route: [label, page, tool]
const MENU = [
  ["Learn", [["learn", "Learn HDFS", learn], ["commands", "Command guide", commands]]],
  ["HDFS", [["hdfs", "HDFS files", files, "hdfs"], ["trash", "HDFS trash", trash, "hdfs"]]],
  ["terminal", "Terminal", null],
  ["overview", "Containers", overview],
  ["Query", [["hive", "Hive SQL", hive, "hive"], ["sparksql", "Spark SQL", sparkSql, "spark"], ["hbase", "HBase tables", hbase, "hbase"]]],
  ["Streaming", [["kafka", "Kafka topics", topics, "kafka"], ["groups", "Kafka groups", groups, "kafka"], ["flink", "Flink jobs", flink, "flink"], ["flume", "Flume", flume, "flume"]]],
  ["Jobs", [["spark", "Spark", spark, "spark"], ["yarn", "YARN", yarn, "yarn"], ["airflow", "Airflow", airflow, "airflow"]]],
  ["Dashboards", [["grafana", "Grafana", grafana, "grafana"], ["influxdb", "InfluxDB", influx, "influxdb"]]],
  ["activity", "Activity", activity],
];
const PAGES = Object.fromEntries(MENU.flatMap(m => Array.isArray(m[1]) ? m[1] : [m]).map(m => [m[0], m]));
const side = document.getElementById("side"), page = document.getElementById("page"), term = document.getElementById("terminals");
const lamps = {}, links = {};
const brand = h("small"), running = h("span.count", { hidden: true });
let current = null, tools = {};
// the container where a tool's commands run
export const main = id => tools[id]?.main;

function menu() {
  const link = ([id, label, , tool], top) => {
    const lamp = tool && (lamps[id] = h("span.lamp", { role: "img" }));
    return links[id] = h("a", { href: "#/" + id, class: top ? "top" : "" }, label, lamp, id === "activity" && running);
  };
  const shut = store("shut") || [];
  fill(side, h("div.brand", "HDFS Client", brand), MENU.map(m => Array.isArray(m[1])
    ? h("details", { open: !shut.includes(m[0]), ontoggle: e => store("shut", e.target.open ? (store("shut") || []).filter(x => x !== m[0]) : [...new Set([...(store("shut") || []), m[0]])]) }, h("summary", m[0]), m[1].map(x => link(x)))
    : link(m, true)),
    h("div.foot", button("Light or dark", () => { const d = document.documentElement.dataset; d.theme = d.theme === "dark" ? "light" : "dark"; try { localStorage.theme = d.theme; } catch { } })));
}

const WORDS = { running: "running", partial: "partly running", stopped: "stopped", missing: "no container" };
export async function refresh() {
  try {
    const o = await api("overview");
    tools = Object.fromEntries(o.tools.map(t => [t.id, t]));
    brand.textContent = "HDFS is " + (WORDS[tools.hdfs.state] === "no container" ? "not installed yet" : WORDS[tools.hdfs.state]);
    for (const [id, lamp] of Object.entries(lamps)) {
      const t = tools[PAGES[id][3]];
      lamp.className = "lamp " + t.state; lamp.title = WORDS[t.state]; lamp.ariaLabel = WORDS[t.state];
      links[id].classList.toggle("off", t.state === "missing" || t.state === "stopped");
      links[id].hidden = t.state === "missing" && t.id !== "hdfs"; // tools this computer does not have
    }
    for (const d of side.querySelectorAll("details")) d.hidden = [...d.querySelectorAll("a")].every(a => a.hidden);
    const n = (await api("jobs")).filter(j => j.status === "running").length;
    running.hidden = !n; running.textContent = n;
    return o;
  } catch (e) { brand.textContent = e.status === 503 ? "Docker is not running" : "No connection"; throw e; }
}

export async function startTool(id, b) {
  const done = await act(b, () => api(`tools/${id}/start`, {}), v => v.started.length ? `Started ${v.started.join(", ")}` : "Everything was already running");
  await refresh().catch(() => { });
  return done;
}

async function show() {
  const [id, ...rest] = location.hash.replace(/^#\/?/, "").split("/");
  const entry = PAGES[id] || PAGES.learn;
  current?.stop.forEach(f => f());
  const me = current = { stop: [] };
  for (const [k, a] of Object.entries(links)) k === entry[0] ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
  document.title = entry[1] + ", HDFS Client";
  const isTerm = entry[0] === "terminal";
  term.hidden = !isTerm; page.hidden = isTerm;
  if (isTerm) return terminals(term, decodeURIComponent(rest[0] || ""));
  const ctx = {
    arg: decodeURIComponent(rest.join("/")),
    alive: () => current === me,
    onLeave: f => current === me ? me.stop.push(f) : f(),
    // repeats only while the page is open and visible
    every: (ms, f) => { const t = setInterval(() => { if (!document.hidden) f(); }, ms); ctx.onLeave(() => clearInterval(t)); },
    problem: e => problem(e, entry[3], show),
  };
  const box = h("div.stack");
  fill(page, box);
  document.querySelector("main").scrollTop = 0;
  try { await entry[2](box, ctx); }
  catch (e) { if (current === me) fill(box, h("h1", entry[1]), problem(e, entry[3], show)); if (!e.data) console.error(e); }
}

function problem(e, tool, again) {
  const t = tools[tool];
  if (t && (t.state === "stopped" || t.state === "partial" && e.status === 409))
    return h("div.panel.empty", h("p", `${t.name} is stopped.`), button(`Start ${t.name}`, async b => {
      b.textContent = "Starting…";
      if (await startTool(tool, b)) { fill(page, waiting(`${t.name} is starting. Some tools need a minute or two.`)); await sleep(6000); }
      again();
    }, "main"));
  return h("div.stack", h("div.note.bad", { role: "alert" }, e.message), h("div.row", button("Try again", again), t && h("a.button", { href: "#/overview" }, "Open Containers")));
}

menu();
refresh().catch(() => { }).finally(show);
addEventListener("hashchange", () => { show(); page.focus({ preventScroll: true }); });
setInterval(() => { if (!document.hidden) refresh().catch(() => { }); }, 8000);
addEventListener("unhandledrejection", e => { if (e.reason?.data) { toast(e.reason.message, true); e.preventDefault(); } });
