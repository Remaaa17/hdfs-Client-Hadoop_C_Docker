import { h, fill, api, act, ask, button, head, confirm, table, when, span, num, count, waiting, tag, dialog, follow, bytes, q, toast } from "./ui.js";
import { showLogs } from "./overview.js";

export function jobDialog(job, title = job.title, after) {
  const view = follow(job, { done: j => { if (j.error) view.box.append(h("div.note.bad", { role: "alert" }, j.error)); after?.(j); } });
  dialog(title, close => h("div.in", h("h2", title), h("p.dim", "You can close this. It goes on, and Activity shows it."), view.box, h("div.row.end", button("Close", close))), { wide: true, onclose: view.leave });
}

export async function flink(box, ctx) {
  const facts = h("div.facts"), list = h("div.panel"), hint = h("div");
  fill(box, head("Flink jobs", null), facts, hint, list);
  async function load() {
    const f = await api("flink");
    if (!ctx.alive()) return;
    const run = f.jobs.filter(j => j.state === "RUNNING").length;
    fill(facts, h("span", "Running jobs ", h("b", run)), h("span", "Free slots ", h("b", `${f.free} of ${f.slots}`)), h("span", "Version ", h("b", f.version)));
    fill(hint, !run && f.crypto && h("div.panel.empty", h("p", "No job is running. Flink forgets its jobs every time it restarts."), h("div.row", { style: "justify-content:center" }, button("Start the two crypto jobs", b => step(b, "flink"), "main"), button("Start the one that writes straight to InfluxDB", b => step(b, "direct")))));
    fill(list, table([{ label: "Job", value: j => j.name, wrap: true, show: j => button(j.name, () => detail(j), "link") }, { label: "State", value: j => j.state, show: j => tag(j.state) }, { label: "Started", value: j => j.started, show: j => when(j.started) }, { label: "Time", num: true, value: j => j.duration, show: j => span(j.duration / 1000) },
      { label: "", show: j => j.state === "RUNNING" && button("Cancel", () => confirm(`Cancel ${j.name}?`, "The job stops and Flink does not start it again by itself.", "Cancel job", async () => { await api(`flink/${j.id}/cancel`, {}); toast("Cancelling"); setTimeout(load, 1500); }), "danger") }], f.jobs, { empty: "Flink has no jobs." }));
  }
  const step = async (b, s) => { const j = await act(b, () => api("pipeline/step/" + s, {})); if (j) jobDialog(j, j.title, load); };
  function detail(j) { dialog(j.name, close => { const body = h("div.stack", waiting("Loading…")); api("flink/" + j.id).then(d => fill(body, d.error && h("details", { open: d.state !== "RUNNING" }, h("summary", "Last error"), h("pre.log", d.error)), h("div.panel", table([{ label: "Step", value: s => s.name, wrap: true }, { label: "State", value: s => s.status, show: s => tag(s.status) }, { label: "Read", num: true, value: s => s.read }, { label: "Written", num: true, value: s => s.written }, { label: "At once", num: true, value: s => s.parallelism }], d.steps)))).catch(e => fill(body, h("div.note.bad", e.message))); return h("div.in", h("h2", j.name), body, h("div.row.end", button("Close", close))); }, { wide: true }); }
  await load();
  ctx.every(5000, () => load().catch(() => { }));
}

export async function flume(box, ctx) {
  const state = h("div.panel.pad", waiting("Checking…")), log = h("pre.log");
  const load = async () => {
    const t = (await api("overview")).tools.find(t => t.id === "flume"), c = t.containers[0];
    if (!c) throw new Error("Flume has no container on this computer yet. Create it with your docker compose file.");
    api(`containers/${c.name}/logs?lines=200`).then(l => { log.textContent = l.text || "This log is empty."; log.scrollTop = log.scrollHeight; }).catch(e => { log.textContent = e.message; });
    if (!c.running) return ctx.alive() && fill(state, ctx.problem({ message: "Flume is stopped.", status: 409 }));
    const g = (await api("kafka/groups").catch(() => [])).find(g => g.name === "flume-hdfs-consumer");
    if (ctx.alive()) fill(state, h("div.facts", h("span", tag("running")), g ? [h("span", "Messages waiting in Kafka ", h("b", num(g.lag))), h("span", g.lag < 20000 ? "It keeps up." : "It is behind. Give it time, or check the log below.")] : h("span.dim", "Kafka did not say how far Flume has read.")));
  };
  fill(box, head("Flume", "Copies trades from Kafka into HDFS, under /crypto/trades.", button("Refresh", b => act(b, load)), h("a.button", { href: "#/hdfs/crypto/trades" }, "Open the folder")), state, h("h2", "Log"), log);
  await load();
}

export async function spark(box, ctx) {
  const live = h("div"), workers = h("div"), apps = h("div.panel");
  const file = h("input", { type: "file", accept: ".py", hidden: true, onchange: async e => { const f = e.target.files[0]; e.target.value = ""; if (f) submit(f); } });
  fill(box, head("Spark", null, h("a.button", { href: "#/sparksql" }, "Spark SQL"), button("Run a Python job", () => file.click(), "main"), file), live, workers, h("h2", "Jobs known to the master"), apps);
  async function load() {
    const s = await api("spark");
    if (!ctx.alive()) return;
    fill(live, s.live.map(a => h("div.panel.pad.stack", h("div.row", h("h2", a.name), tag("running"), h("a.button.push", { href: a.web, target: "_blank", rel: "noopener" }, "Spark page")), h("div.bar", h("i", { style: `width:${a.of ? a.tasks / a.of * 100 : 0}%` })), h("p.dim", `${a.done} of ${count(a.stages, "stage")} finished` + (a.of ? `, ${num(a.tasks)} of ${num(a.of)} tasks in the current one` : "")))), !s.live.length && h("div.note", "No Spark job is running."));
    fill(workers, h("div.facts", s.workers.length ? s.workers.map(w => h("span", `Worker ${w.host} `, tag(w.state), ` ${w.cores} cores, ${bytes(w.memory * 1048576)}`)) : h("span.dim", "No worker. Jobs run inside the master, which is how the crypto project works.")));
    fill(apps, table([{ label: "Job", value: a => a.name, wrap: true }, { label: "State", value: a => a.state, show: a => tag(a.state) }, { label: "Started", value: a => a.started, show: a => when(a.started) }, { label: "Time", num: true, value: a => a.seconds, show: a => span(a.seconds) }], s.apps, { empty: "Jobs sent to the cluster appear here. Jobs run on the master itself do not." }));
  }
  async function submit(f) {
    const code = await f.text();
    ask(`Run ${f.name}`, { go: "Run", text: "The file is copied into the Spark container, run, and removed again. It uses up to 900 MB of memory.", fields: [{ name: "args", label: "Arguments", placeholder: "--input hdfs://namenode:9000/data", hint: "Optional. Put a value with spaces in double quotes." }, { name: "cluster", label: "Send it to the Spark worker", type: "checkbox" }],
      submit: async v => { const args = [...v.args.matchAll(/"([^"]*)"|(\S+)/g)].map(m => m[1] ?? m[2]); jobDialog(await api("spark/submit", { name: f.name, code, args, cluster: v.cluster }), "Spark job: " + f.name, load); } });
  }
  await load();
  ctx.every(4000, () => load().catch(() => { }));
}

export async function yarn(box, ctx) {
  const facts = h("div.facts"), list = h("div.panel");
  fill(box, head("YARN", "MapReduce, Hive and other jobs that run on the Hadoop cluster."), facts, list);
  async function load() {
    const y = await api("yarn");
    if (!ctx.alive()) return;
    fill(facts, h("span", "Nodes ", h("b", y.nodes)), h("span", "Memory ", h("b", `${num(y.memory_used)} of ${num(y.memory)} MB`)), h("span", "Cores ", h("b", `${y.cores_used} of ${y.cores}`)), !y.nodes && tag("no node is connected, so jobs will wait", "warn"));
    fill(list, table([{ label: "Job", value: a => a.name, wrap: true, show: a => h("div", a.name, h("div.dim.mono", a.id), a.note && h("div.dim", a.note)) }, { label: "Type", value: a => a.type }, { label: "State", value: a => a.state, show: a => tag(a.state === "FINISHED" ? a.result : a.state) }, { label: "Progress", num: true, value: a => a.progress, show: a => Math.round(a.progress) + "%" }, { label: "Started", value: a => a.started, show: a => when(a.started) }, { label: "Time", num: true, value: a => a.seconds, show: a => span(a.seconds) },
      { label: "", show: a => h("div.row", button("Log", async b => { const j = await act(b, () => api(`yarn/${a.id}/logs`, {})); if (j) jobDialog(j); }), /RUNNING|ACCEPTED|SUBMITTED/.test(a.state) && button("Stop", () => confirm(`Stop ${a.name}?`, "The job ends and its work so far is lost.", "Stop job", async () => { await api(`yarn/${a.id}/kill`, {}); load(); }), "danger")) }], y.apps, { empty: "No jobs since YARN was started." }));
  }
  await load();
  ctx.every(5000, () => load().catch(() => { }));
}

export async function airflow(box, ctx) {
  const list = h("div.stack", waiting("Asking Airflow. It needs 10 to 20 seconds to answer."));
  fill(box, head("Airflow", null, button("Refresh", b => act(b, load))), list);
  async function load() {
    const dags = await api("airflow");
    if (!ctx.alive()) return;
    fill(list, dags.length ? dags.map(d => {
      const runs = h("div", waiting("Loading the runs…")), tasks = h("div");
      const more = async () => { try { const r = await api(`airflow/${encodeURIComponent(d.id)}/runs`); if (ctx.alive()) fill(runs, table([{ label: "Run", value: x => x.id, wrap: true }, { label: "State", value: x => x.state, show: x => tag(x.state) }, { label: "Started", value: x => x.started, show: x => when(x.started) }, { label: "Time", num: true, value: x => x.ended ? new Date(x.ended) - new Date(x.started) : null, show: x => x.ended ? span((new Date(x.ended) - new Date(x.started)) / 1000) : "" }], r, { empty: "It has never run.", pick: steps })); } catch (e) { fill(runs, h("div.note.bad", e.message)); } };
      const steps = async r => { fill(tasks, waiting("Loading the steps…")); try { const t = await api(`airflow/${encodeURIComponent(d.id)}/tasks?` + q({ run: r.id })); fill(tasks, h("div.pad", h("h3", "Steps of " + r.id)), table([{ label: "Step", value: x => x.id }, { label: "State", value: x => x.state, show: x => tag(x.state ?? "waiting") }, { label: "Started", value: x => x.started, show: x => when(x.started) }, { label: "Time", num: true, value: x => x.ended ? new Date(x.ended) - new Date(x.started) : null, show: x => x.ended ? span((new Date(x.ended) - new Date(x.started)) / 1000) : "" }], t)); } catch (e) { fill(tasks, h("div.note.bad", e.message)); } };
      more();
      const run = what => async b => { if (await act(b, () => api(`airflow/${encodeURIComponent(d.id)}/${what}`, {}), "Done")) load(); };
      return h("div.panel", h("div.pad.row", h("h2", d.id), d.paused ? tag("paused") : tag("on schedule", "good"), h("span.push"), button(d.paused ? "Turn on" : "Pause", run(d.paused ? "unpause" : "pause")), button("Run now", () => confirm(`Run ${d.id} now?`, d.id === "crypto_batch" ? "The last full run took about 75 minutes and used most of the computer." + (d.paused ? " It is paused, so the run waits until you turn it on." : "") : "It starts straight away.", "Run now", async () => { await api(`airflow/${encodeURIComponent(d.id)}/trigger`, {}); toast("Started"); setTimeout(more, 3000); }, false), "main")), runs, h("p.pad.dim", "Click a run to see its steps."), tasks);
    }) : h("div.panel.empty", "Airflow has no workflows."));
  }
  await load();
}
export { showLogs };
