// Small helpers shared by every page. Text always goes in as text, never as HTML.
export function h(tag, attrs, ...kids) {
  const [name, ...cls] = tag.split(".");
  const e = document.createElement(name || "div");
  if (cls.length) e.className = cls.join(" ");
  if (attrs && (attrs instanceof Node || typeof attrs !== "object" || Array.isArray(attrs))) { kids.unshift(attrs); attrs = null; }
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "class") e.className += " " + v;
    else if (k in e && !["list", "form"].includes(k)) e[k] = v;
    else e.setAttribute(k, v);
  }
  add(e, kids);
  return e;
}
function add(e, kids) { for (const k of kids.flat(9)) if (k != null && k !== false) e.append(k); }
export function fill(e, ...kids) { e.replaceChildren(); add(e, kids); return e; }

export class Problem extends Error { constructor(data, status) { super(data.error || `The client answered with code ${status}.`); this.data = data; this.status = status; } }
export async function api(path, body, opt = {}) {
  let r;
  try {
    r = await fetch("/api/" + path, body === undefined ? opt : { method: "POST", headers: { "Content-Type": "application/json", "X-BDC": "1" }, body: JSON.stringify(body), ...opt });
  } catch { throw new Problem({ error: "The client is not running. Start it again with run.bat, then reload this page." }, 0); }
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Problem(data, r.status);
  return data;
}
export const q = o => new URLSearchParams(Object.entries(o).filter(([, v]) => v != null && v !== "")).toString();

export function toast(text, bad) {
  const t = h("div.toast", { class: bad ? "bad" : "" }, text);
  document.getElementById("toasts").append(t);
  setTimeout(() => t.remove(), bad ? 9000 : 4000);
}
// Runs an action from a button: shows that it works, and shows the problem if there is one
export async function act(button, f, done) {
  if (button?.disabled) return;
  if (button) button.disabled = true;
  try { const v = await f(); if (done) toast(typeof done === "function" ? done(v) : done); return v ?? true; }
  catch (e) { toast(e.message, true); }
  finally { if (button) button.disabled = false; }
}
export const button = (label, f, cls = "", extra = {}) => h("button", { type: "button", class: cls, onclick: e => f(e.currentTarget), ...extra }, label);

const units = ["B", "KB", "MB", "GB", "TB", "PB"];
export function bytes(n) { let i = 0; while (n >= 1024 && i < 5) { n /= 1024; i++; } return (i && n < 100 ? n.toFixed(1) : Math.round(n)) + " " + units[i]; }
export const num = n => n == null ? "" : Number(n).toLocaleString("en-US", { maximumFractionDigits: 1 });
export const count = (n, one, many = one + "s") => `${num(n)} ${n === 1 ? one : many}`;
export const when = ms => { const d = new Date(ms); return isNaN(d) || !ms ? "" : d.toLocaleString("en-GB", { day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", second: "2-digit" }); };
export function span(s) { s = Math.round(s); if (s < 60) return s + " s"; if (s < 3600) return `${Math.floor(s / 60)} min ${s % 60} s`; if (s < 86400) return `${Math.floor(s / 3600)} h ${Math.floor(s % 3600 / 60)} min`; return `${Math.floor(s / 86400)} d ${Math.floor(s % 86400 / 3600)} h`; }

const GOOD = /^(running|success|succeeded|finished|done|alive|complete|enabled|active)$/i, BAD = /^(failed|killed|error|dead|upstream_failed|failing|stopped)$/i;
export const tag = (s, kind) => h("span.tag", { class: kind ?? (GOOD.test(s) ? "good" : BAD.test(s) ? "bad" : /queued|scheduled|created|restarting|accepted|canceling|paused|waiting/i.test(s) ? "warn" : "") }, String(s ?? "").toLowerCase().replaceAll("_", " "));

export function dialog(title, content, { wide, onclose } = {}) {
  const d = h("dialog", { class: wide ? "wide" : "" });
  d.append(content(() => d.close(), d));
  d.setAttribute("aria-label", title);
  d.addEventListener("close", () => { d.remove(); onclose?.(); });
  document.body.append(d);
  d.showModal();
  return d;
}
// fields: [{name,label,value,type,options,hint,placeholder}]. submit(values) may throw: the dialog stays open with the message
// command(values) shows the matching terminal command while the student types
export function ask(title, { text, fields = [], go = "Save", danger, submit, command }) {
  return dialog(title, close => {
    const err = h("div.note.bad", { hidden: true, role: "alert" });
    const send = h("button.main", { type: "submit", class: danger ? "danger" : "" }, go);
    const inputs = {}, values = () => Object.fromEntries(Object.entries(inputs).map(([k, i]) => [k, i.type === "checkbox" ? i.checked : i.value]));
    const same = command && h("code.same"), show = () => { if (same) same.textContent = command(values()); };
    const form = h("form", { oninput: show, onsubmit: async e => {
      e.preventDefault(); send.disabled = true; err.hidden = true;
      try { await submit(values()); close(); }
      catch (x) { err.textContent = x.message; err.hidden = false; send.disabled = false; }
    } }, h("h2", title), text && (text instanceof Node ? text : h("p", text)),
      fields.map(f => {
        const i = inputs[f.name] = f.options ? h("select", f.options.map(o => h("option", { value: o.value ?? o }, o.label ?? o)))
          : f.type === "textarea" ? h("textarea", { rows: 5 }) : h("input", { type: f.type || "text", placeholder: f.placeholder || "", autocomplete: "off", spellcheck: false, min: f.min });
        if (f.type === "checkbox") { i.checked = !!f.value; return h("label.check", i, f.label); }
        if (f.value != null) i.value = f.value;
        return h("label.field", f.label, i, f.hint && h("span.dim", f.hint));
      }), same && h("div.field", h("span.dim", "The same in the terminal"), same), err, h("div.row.end", button("Cancel", close), send));
    show();
    return form;
  });
}
// For things that cannot be undone, the name has to be typed
export const confirmName = (title, text, name, go, submit) => ask(title, { text, go, danger: true, fields: [{ name: "n", label: `Type ${name} to confirm` }],
  submit: v => { if (v.n !== name) throw new Error(`That does not match ${name}.`); return submit(); } });
export const confirm = (title, text, go, submit, danger = true, command) => ask(title, { text, go, danger, submit, command });

// columns: [{label, value(row), show(row), num, wrap}]. value sorts, show draws
export function table(columns, rows, { pick, picked, empty = "Nothing here yet.", page = 300, sort } = {}) {
  let by = sort?.[0] ?? null, down = sort?.[1] ?? false, limit = page;
  const box = h("div");
  const val = (c, r) => (c.value || (() => ""))(r);
  function draw() {
    if (!rows.length) return fill(box, h("div.empty", empty));
    let list = rows;
    if (by != null) list = [...rows].sort((a, b) => {
      const x = val(columns[by], a), y = val(columns[by], b);
      if (x == null || y == null) return (x == null) - (y == null);
      return (typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y), "en", { numeric: true })) * (down ? -1 : 1);
    });
    fill(box, h("div.scroll", h("table", h("thead", h("tr", columns.map((c, i) => h("th", { class: c.num ? "num" : "", "aria-sort": by === i ? (down ? "descending" : "ascending") : null },
      c.value ? h("button", { onclick: () => { down = by === i && !down; by = i; draw(); } }, c.label, by === i ? (down ? " ↓" : " ↑") : "") : c.label)))),
      h("tbody", list.slice(0, limit).map(r => h("tr", { class: (pick ? "pickable " : "") + (picked?.(r) ? "picked" : ""), onclick: pick && (e => { if (!e.target.closest("button,a,input")) pick(r, e); }) },
        columns.map(c => h("td", { class: (c.num ? "num " : "") + (c.wrap ? "wrap" : "") }, c.show ? c.show(r) : c.num ? num(val(c, r)) : val(c, r)))))))),
      list.length > limit && h("div.pad.row", h("span.dim", `Showing ${num(limit)} of ${num(list.length)}`), button("Show more", () => { limit += 1000; draw(); })));
  }
  draw();
  return box;
}
// A result table from SQL or InfluxDB
export function grid({ columns, rows, more }, name = "result") {
  const cols = columns.map((c, i) => ({ label: c, value: r => { const v = r[i]; return typeof v === "string" && v !== "" && !isNaN(v) ? +v : v; }, wrap: true,
    show: r => r[i] == null ? h("span.null", "null") : String(r[i]) }));
  if (!columns.length) return h("div.empty", "It worked. This statement returns no rows.");
  return h("div", h("div.pad.row", h("b", count(rows.length, "row")), more && h("span.dim", "There are more. Raise the limit to see them."),
    button("Save as CSV", () => saveCsv(columns, rows, name), "push")), table(cols, rows, { empty: "No rows." }));
}
export function saveCsv(columns, rows, name) {
  const cell = v => v == null ? "" : /[",\r\n]/.test(v) ? `"${String(v).replaceAll('"', '""')}"` : v;
  const a = h("a", { href: URL.createObjectURL(new Blob(["\ufeff" + [columns, ...rows].map(r => r.map(cell).join(",")).join("\r\n")], { type: "text/csv" })), download: name + ".csv" });
  a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

// Follows a long command. Shows its output and a Stop button; done(job) gets the finished job
export function follow(job, { log = true, done, live, quiet } = {}) {
  let next = 0, gone = false;
  const out = h("pre.log", { hidden: true, tabIndex: 0 }), state = h("span"), stop = button("Stop", b => act(b, () => api(`jobs/${job.id}/stop`, {})), "danger");
  const box = h("div.stack", quiet ? null : h("div.row", state, stop), log && out);
  (async function loop() {
    let fails = 0;
    while (!gone) {
      let j;
      try { j = await api(`jobs/${job.id}?after=${next}`); fails = 0; }
      catch (e) { if (e.status === 404 || ++fails > 5) { fill(state, e.message); stop.hidden = true; return; } await sleep(1500); continue; }
      next = j.next;
      if (live) live(j.lines); else if (j.lines.length) {
        const end = out.scrollHeight - out.scrollTop - out.clientHeight < 40;
        out.hidden = false; out.append(...j.lines.map(l => h("span", { class: l.s }, l.t + "\n")));
        while (out.childNodes.length > 3000) out.firstChild.remove();
        if (end) out.scrollTop = out.scrollHeight;
      }
      fill(state, tag(j.status), " ", h("span.dim", span(j.seconds)));
      if (j.status !== "running") { stop.hidden = true; if (!gone) done?.(j); return; }
      await sleep(j.lines.length ? 400 : 900);
    }
  })();
  return { box, leave: () => { gone = true; } };
}
export const copy = text => navigator.clipboard.writeText(text).then(() => toast("Copied"), () => toast("The browser did not allow copying. Select the text instead.", true));
export const sleep = ms => new Promise(r => setTimeout(r, ms));
export const waiting = text => h("div.wait", { role: "status" }, text);
export const head = (title, about, ...tools) => h("div.head", h("div", h("h1", title), about && h("p", about)), h("div.row", tools));
export function store(key, value) { try { if (value === undefined) return JSON.parse(localStorage[key] ?? "null"); localStorage[key] = JSON.stringify(value); } catch { return null; } }
