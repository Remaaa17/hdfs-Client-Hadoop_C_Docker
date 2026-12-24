import { h, fill, api, act, button, bytes, head, tag, dialog, confirm, table, when, span, follow, waiting } from "./ui.js";
import { refresh, startTool } from "./main.js";

export function showLogs(name) {
  dialog("Log of " + name, close => {
    const pre = h("pre.log", "Loading…");
    const load = async () => { try { pre.textContent = (await api(`containers/${encodeURIComponent(name)}/logs?lines=400`)).text || "This log is empty."; } catch (e) { pre.textContent = e.message; } pre.scrollTop = pre.scrollHeight; };
    load();
    return h("div.in", h("div.row", h("h2", "Log of " + name), button("Refresh", load, "push"), button("Close", close)), pre);
  }, { wide: true });
}

function container(c, stats, again) {
  dialog(c.name, close => {
    const s = stats[c.name];
    const run = (what, done) => b => act(b, () => api(`containers/${encodeURIComponent(c.name)}/${what}`, {}), done).then(ok => { if (ok) { close(); again(); } });
    return h("div.in", h("h2", c.name), h("div.facts", h("span", tag(c.running ? "running" : c.status, c.running ? "good" : "")), c.health && h("span", "Health ", h("b", c.health)),
      s && h("span", "Memory ", h("b", bytes(s.memory))), s && h("span", "CPU ", h("b", s.cpu)), !c.running && c.exit_code > 0 && h("span", "Ended with code ", h("b", c.exit_code))),
      h("p.dim", c.image), Object.keys(c.ports).length > 0 && h("p", "Ports on this computer: ", Object.values(c.ports).join(", ")),
      h("div.row", c.running ? [button("Restart", run("restart", `Restarted ${c.name}`)), button("Stop", run("stop", `Stopped ${c.name}`), "danger"), h("a.button", { href: "#/terminal/" + encodeURIComponent(c.name), onclick: close }, "Open terminal")] : button("Start", run("start", `Started ${c.name}`), "main"),
        button("Log", () => { close(); showLogs(c.name); }), button("Close", close, "push")));
  });
}

export async function overview(box, ctx) {
  let stats = {};
  const list = h("div.panel"), other = h("div"), facts = h("div.facts"), warn = h("div");
  fill(box, head("Containers", "Every tool runs in its own Docker container. Start and stop them here."), facts, warn, list, other);
  const state = { running: "Running", partial: "Partly running", stopped: "Stopped", missing: "No container" };
  async function draw() {
    const o = await refresh();
    if (!ctx.alive()) return;
    fill(list, o.tools.filter(t => t.state !== "missing" || t.id === "hdfs").map(t => h("div.tool", { class: t.state },
      h("div", t.state === "missing" ? h("b", t.name) : h("a", { href: "#/" + t.page }, h("b", t.name)), h("div.dim", state[t.state])),
      h("div.names", t.containers.map(c => h("button.link", { onclick: () => container(c, stats, draw) }, h("span.dot", { class: c.running ? "up" : "" }), c.name, stats[c.name] && h("span.dim", bytes(stats[c.name].memory))))),
      h("div.row", t.web && h("a.button", { href: t.web, target: "_blank", rel: "noopener" }, "Web page"),
        (t.state === "stopped" || t.state === "partial") && button("Start", async b => { await startTool(t.id, b); draw(); }, "main"),
        (t.state === "running" || t.state === "partial") && button("Stop", () => confirm(`Stop ${t.name}?`, `This stops ${t.containers.filter(c => c.running).map(c => c.name).join(", ")}. No data is deleted, but tools that use ${t.name} will stop working.`, "Stop", async () => { await api(`tools/${t.id}/stop`, {}); draw(); }))))));
    fill(other, o.other.length > 0 && h("div.panel", h("div.pad", h("h2", "Other containers")), h("div.tool.names", h("div.names", o.other.map(c => h("button.link", { onclick: () => container(c, stats, draw) }, h("span.dot", { class: c.running ? "up" : "" }), c.name))))));
  }
  async function measure() {
    stats = await api("stats").catch(() => ({}));
    if (!ctx.alive()) return;
    const all = Object.values(stats), used = all.reduce((a, s) => a + s.memory, 0), limit = Math.max(0, ...all.map(s => s.limit));
    fill(facts, h("span", "Containers running ", h("b", all.length)), limit > 0 && h("span", "Memory ", h("b", `${bytes(used)} of ${bytes(limit)}`)));
    fill(warn, limit > 0 && used / limit > .85 && h("div.note.warn", "Docker is almost out of memory. Stop the tools you do not need before starting another one."));
    draw().catch(() => { });
  }
  await draw();
  measure();
  ctx.every(20000, measure);
}

export async function activity(box, ctx) {
  const list = h("div.panel", waiting("Loading…")), detail = h("div");
  let view;
  fill(box, head("Activity", "Queries and jobs started from this client since it was opened. The last 40 are kept."), list, detail);
  ctx.onLeave(() => view?.leave());
  async function draw() {
    const jobs = await api("jobs");
    if (ctx.alive()) fill(list, table([{ label: "What", value: j => j.title, wrap: true }, { label: "Kind", value: j => j.kind }, { label: "State", value: j => j.status, show: j => tag(j.status) },
      { label: "Started", value: j => j.started, show: j => when(j.started * 1000) }, { label: "Time", num: true, value: j => j.seconds, show: j => span(j.seconds) }], jobs,
      { empty: "Nothing yet. Queries and Spark jobs you start appear here.", pick: j => { view?.leave(); view = follow(j, { done: x => x.error && view.box.prepend(h("div.note.bad", x.error)) }); fill(detail, h("div.panel.pad.stack", h("h2", j.title), view.box)); } }));
  }
  await draw();
  ctx.every(3000, draw);
}
