import { h, fill, api, act, ask, button, head, confirmName, table, toast, num, when, q, waiting, follow, tag, dialog, count } from "./ui.js";

const pretty = v => { try { return JSON.stringify(JSON.parse(v), null, 2); } catch { return v; } };
export async function topics(box, ctx) {
  if (ctx.arg) return topic(box, ctx, ctx.arg);
  const list = h("div.panel", waiting("Asking Kafka. This takes a few seconds."));
  let hidden = false, all = [];
  const inner = h("input", { type: "checkbox", onchange: e => { hidden = e.target.checked; draw(); } });
  fill(box, head("Kafka topics", null, h("label.check", inner, "Show Kafka's own topics"), button("Refresh", b => act(b, load)), button("New topic", create, "main")), list);
  async function load() { all = await api("kafka/topics"); if (ctx.alive()) draw(); }
  const draw = () => fill(list, table([{ label: "Topic", value: t => t.name, wrap: true, show: t => h("a", { href: "#/kafka/" + encodeURIComponent(t.name) }, t.name) }, { label: "Messages kept", num: true, value: t => t.messages },
    { label: "Partitions", num: true, value: t => t.partitions }, { label: "Copies", num: true, value: t => t.replication },
    { label: "State", value: t => t.layout.some(p => p.behind) ? 0 : 1, show: t => t.layout.some(p => p.behind) ? tag("a copy is behind", "warn") : tag("ok", "good") }], all.filter(t => hidden || !t.internal), { empty: "There are no topics yet. Create the first one." }));
  function create() { ask("New topic", { go: "Create topic", fields: [{ name: "topic", label: "Name" }, { name: "partitions", label: "Partitions", type: "number", min: 1, value: 3 }, { name: "replication", label: "Copies", type: "number", min: 1, value: 1, hint: "Not more than the number of brokers." }], submit: async v => { await api("kafka/create", { ...v, partitions: +v.partitions, replication: +v.replication }); toast(`Created ${v.topic}`); load(); } }); }
  await load();
}

async function topic(box, ctx, name) {
  const info = h("div"), out = h("div.panel"), where = h("select", { ariaLabel: "Which messages" }, h("option", { value: "latest" }, "Newest"), h("option", { value: "oldest" }, "Oldest"), h("option", { value: "offset" }, "From an offset"));
  const n = h("select", { ariaLabel: "How many" }, [20, 50, 100, 500].map(x => h("option", { value: x }, x))), part = h("select", { ariaLabel: "Partition" }, h("option", { value: "" }, "All partitions"));
  const off = h("input", { type: "number", min: 0, placeholder: "Offset", hidden: true, style: "width:110px" });
  const live = button("Watch live", watch), read = button("Read", b => act(b, load), "main");
  let view, rows = [], find = "", watched = false;
  const search = h("input", { type: "search", placeholder: "Find in these messages", oninput: e => { find = e.target.value.toLowerCase(); draw(); } });
  where.onchange = () => { off.hidden = where.value !== "offset"; };
  fill(box, head(name, h("a", { href: "#/kafka" }, "All topics"), button("Send a message", send), button("More partitions", grow), button("Delete topic", () => confirmName(`Delete ${name}?`, "All its messages are deleted for good.", name, "Delete topic", async () => { await api("kafka/delete", { topic: name }); toast(`Deleted ${name}`); location.hash = "#/kafka"; }), "danger")),
    info, h("div.row", where, off, n, part, read, live, h("span.push"), search), out);
  ctx.onLeave(() => leave());
  let live_job = null;
  function leave() { view?.leave(); view = null; if (live_job) api(`jobs/${live_job}/stop`, {}).catch(() => { }); live_job = null; watched = false; live.textContent = "Watch live"; read.disabled = false; }
  const draw = () => fill(out, h("div.pad.row", h("b", count(rows.length, "message")), watched && h("span.dim", "Live. The newest 200 are kept.")), table([{ label: "Time", value: m => m.time, show: m => when(m.time) }, { label: "Partition", num: true, value: m => m.partition }, { label: "Offset", num: true, value: m => m.offset }, { label: "Key", value: m => m.key, wrap: true, show: m => m.key ?? h("span.null", "none") },
    { label: "Message", wrap: true, show: m => h("button.link.mono", { onclick: () => dialog("Message", close => h("div.in", h("h2", `Partition ${m.partition}, offset ${m.offset}`), h("p", when(m.time), m.key != null && `, key ${m.key}`), h("pre.log", pretty(m.value)), h("div.row.end", button("Copy", () => navigator.clipboard.writeText(m.value).then(() => toast("Copied"))), button("Close", close))), { wide: true }) }, m.value.length > 260 ? m.value.slice(0, 260) + "…" : m.value || "(empty)") }],
    rows.filter(m => !find || (m.value + " " + (m.key ?? "")).toLowerCase().includes(find)), { empty: watched ? "Waiting for the next message…" : "No messages." }));
  async function load() { fill(out, waiting("Reading messages…")); try { rows = await api("kafka/messages?" + q({ topic: name, count: n.value, where: where.value, partition: part.value, offset: off.value })); } catch (e) { fill(out, h("div.note.bad", e.message)); return; } if (ctx.alive()) draw(); }
  async function watch() {
    if (live_job) return leave();
    const job = await act(live, () => api("kafka/tail", { topic: name }));
    if (!job) return;
    if (!ctx.alive()) return api(`jobs/${job.id}/stop`, {});
    live_job = job.id; watched = true; rows = []; live.textContent = "Stop watching"; read.disabled = true; draw();
    view = follow(job, { quiet: true, live: lines => { let hit = false; for (const l of lines) { const m = l.t.match(/^\w+:(-?\d+)\x01Partition:(\d+)\x01Offset:(\d+)\x01([^\x01]*)\x01([^]*)$/); if (m) { rows.unshift({ time: +m[1], partition: +m[2], offset: +m[3], key: m[4] === "null" ? null : m[4], value: m[5] }); hit = true; } } rows.length = Math.min(rows.length, 200); if (hit) draw(); },
      done: j => { live_job = null; const e = j.error; leave(); if (e) toast(e, true); } });
  }
  function send() { ask("Send a message", { go: "Send", fields: [{ name: "key", label: "Key", hint: "Optional. Messages with the same key go to the same partition." }, { name: "value", label: "Message", type: "textarea" }], submit: async v => { await api("kafka/send", { topic: name, ...v }); toast("Sent"); if (!watched) load(); } }); }
  function grow() { ask("More partitions", { go: "Change", text: "Partitions can be added but not removed. Keys may land in a different partition afterwards.", fields: [{ name: "partitions", label: "New number", type: "number", min: 2 }], submit: async v => { await api("kafka/grow", { topic: name, partitions: +v.partitions }); toast("Changed"); about(); } }); }
  async function about() {
    const t = (await api("kafka/topics")).find(t => t.name === name);
    if (!ctx.alive()) return;
    if (!t) return fill(info, h("div.note.bad", "This topic does not exist."));
    fill(part, h("option", { value: "" }, "All partitions"), t.layout.map(p => h("option", { value: p.partition }, "Partition " + p.partition)));
    fill(info, h("div.facts", h("span", "Messages kept ", h("b", num(t.messages))), h("span", "Partitions ", h("b", t.partitions)), h("span", "Copies ", h("b", t.replication)), t.configs && h("span.dim.mono", t.configs)));
  }
  about().catch(e => fill(info, h("div.note.bad", e.message)));
  await load();
}

export async function groups(box, ctx) {
  const list = h("div.stack", waiting("Asking Kafka. This takes a few seconds."));
  fill(box, head("Kafka groups", "A group is a program that reads topics. Waiting messages are the ones it has not read yet.", button("Refresh", b => act(b, load))), list);
  async function load() {
    const g = await api("kafka/groups");
    if (!ctx.alive()) return;
    fill(list, g.length ? g.map(x => h("div.panel", h("div.pad.row", h("h2", x.name), tag(x.active ? "reading" : "not connected", x.active ? "good" : "warn"), h("span.push", h("b", num(x.lag)), " waiting")),
      table([{ label: "Topic", value: p => p.topic, wrap: true }, { label: "Partition", num: true, value: p => p.partition }, { label: "Read up to", num: true, value: p => p.current }, { label: "End", num: true, value: p => p.end }, { label: "Waiting", num: true, value: p => p.lag }], x.parts))) : h("div.panel.empty", "No program reads from Kafka with a group right now."));
  }
  await load();
}
