import { h, fill, api, ask, button, head, confirm, confirmName, table, toast, when, q, waiting, count, tag, saveCsv } from "./ui.js";

export async function hbase(box, ctx) {
  const list = h("div.panel.tree", waiting("Asking HBase. This takes about 10 seconds.")), right = h("div.stack", h("div.panel.empty", "Choose a table."));
  let tables = [], here = ctx.arg;
  fill(box, head("HBase tables", "Every request starts a small program inside HBase, so it takes a few seconds.", button("New table", create)), h("div.split", list, right));
  async function load() {
    tables = await api("hbase/tables");
    if (!ctx.alive()) return;
    fill(list, tables.length ? h("ul", tables.map(t => h("li", h("div", h("button.name", { class: t.name === here ? "here" : "", onclick: () => { here = t.name; load2(); open(t); } }, t.name, !t.enabled && [" ", tag("disabled", "warn")]))))) : h("div.empty", "There are no tables yet."));
  }
  const load2 = () => list.querySelectorAll(".name").forEach((b, i) => b.classList.toggle("here", tables[i].name === here));
  function create() { ask("New table", { go: "Create table", fields: [{ name: "table", label: "Name", placeholder: "shop:orders", hint: "Without a namespace, just write the name." }, { name: "f", label: "Column families", placeholder: "info, stats", hint: "Separated by commas." }], submit: async v => { await api("hbase/create", { table: v.table.trim(), families: v.f.split(",") }); toast(`Created ${v.table}`); load(); } }); }
  function open(t, start = "", back = []) {
    const from = h("input", { type: "search", placeholder: "Start at row key", value: start, onkeydown: e => { if (e.key === "Enter") open(t, from.value); } });
    const rows = h("div.panel", waiting("Reading rows…"));
    const cell = (row = "", column = "", value = "") => ask(row ? "Change a value" : "Add a value", { fields: [{ name: "row", label: "Row key", value: row }, { name: "column", label: "Column", value: column || t.families[0] + ":", hint: "family:name. Families here: " + t.families.join(", ") }, { name: "value", label: "Value", value }], submit: async v => { await api("hbase/put", { table: t.name, ...v }); toast("Saved"); open(t, start, back); } });
    fill(right, h("div.row", h("h2", t.name), t.families.map(f => tag(f, "")), h("span.push"), from, button("Go", () => open(t, from.value)), button("Add a value", () => cell()),
      button("Drop table", () => confirmName(`Drop ${t.name}?`, "The table and all its rows are deleted for good. HBase tables do not go to the trash.", t.name, "Drop table", async () => { await api("hbase/drop", { table: t.name }); toast(`Dropped ${t.name}`); fill(right, h("div.panel.empty", "Choose a table.")); load(); }), "danger")), rows);
    api("hbase/scan?" + q({ table: t.name, start, limit: 50 })).then(d => {
      if (here !== t.name || !ctx.alive()) return;
      const cols = [...new Set(d.rows.flatMap(r => r.cells.map(c => c.column)))].sort();
      const get = (r, c) => r.cells.find(x => x.column === c);
      fill(rows, h("div.pad.row", h("b", count(d.rows.length, "row")), h("span.push"), back.length > 0 && button("Previous", () => open(t, back.at(-1), back.slice(0, -1))), d.next && button("Next", () => open(t, d.next, [...back, start])), button("Save as CSV", () => saveCsv(["row", ...cols], d.rows.map(r => [r.key, ...cols.map(c => get(r, c)?.value)]), t.name.replace(":", "_")))),
        table([{ label: "Row key", value: r => r.key, wrap: true, show: r => h("b.mono", r.key) }, ...cols.map(c => ({ label: c, value: r => get(r, c)?.value, wrap: true, show: r => { const x = get(r, c); return x ? h("button.link", { title: "Written " + when(x.time) + ". Click to change.", onclick: () => cell(r.key, c, x.value) }, x.value || "(empty)") : ""; } })),
          { label: "", show: r => button("Delete row", () => confirm(`Delete row ${r.key}?`, "The whole row is deleted for good.", "Delete row", async () => { await api("hbase/deleterow", { table: t.name, row: r.key }); open(t, start, back); }), "danger") }], d.rows, { empty: "No rows from this key on." }));
    }).catch(e => fill(rows, h("div.note.bad", e.message)));
  }
  await load();
}
