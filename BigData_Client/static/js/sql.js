import { h, fill, api, button, head, follow, grid, store, act, q, waiting, when } from "./ui.js";

const EXAMPLES = {
  hive: ["SHOW DATABASES", "SHOW TABLES", "SELECT current_date"],
  spark: ["SELECT source, count(*) AS trades FROM parquet.`hdfs://namenode:9000/crypto/batch/clean_trades` GROUP BY source", "SELECT * FROM parquet.`hdfs://namenode:9000/crypto/batch/features` LIMIT 100", "SHOW TABLES"],
};
function editor(engine, title, about, browse) {
  return async (box, ctx) => {
    let view;
    const key = "sql-" + engine, given = engine === "spark" && sessionStorage.sparkQuery;
    delete sessionStorage.sparkQuery;
    const text = h("textarea", { rows: 9, spellcheck: false, ariaLabel: "Query", value: given || store(key + "-text") || "", placeholder: "Write SQL here. Ctrl+Enter runs it.", oninput: () => store(key + "-text", text.value),
      onkeydown: e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); start(); } } });
    const limit = h("select", { ariaLabel: "Row limit" }, [100, 1000, 5000].map(n => h("option", { value: n, selected: n === 1000 }, `up to ${n} rows`)));
    const run = button("Run", start, "main"), out = h("div.stack"), past = h("div");
    const set = s => { text.value = s; store(key + "-text", s); text.focus(); };
    const left = h("div.stack");
    fill(box, head(title, about), h("div.split", left, h("div.stack", text, h("div.row", run, limit, h("span.dim", "Runs only the selected text if you select some.")), out)));
    ctx.onLeave(() => view?.leave());

    async function start() {
      const some = text.value.slice(text.selectionStart, text.selectionEnd).trim(), sql = some || text.value;
      view?.leave();
      const job = await act(run, () => api("sql/" + engine, { sql, limit: +limit.value }));
      if (!job) return;
      const result = h("div");
      view = follow(job, { done: j => fill(result, j.error ? h("div.note.bad", { role: "alert" }, j.error) : j.status === "stopped" ? h("div.note", "Stopped.") : h("div.panel", grid(j.result, engine + "-result"))) });
      const log = view.box.querySelector("pre");
      const more = h("details", h("summary", "Output of the tool"), log);
      fill(out, view.box, result, more);
      store(key, [{ sql: sql.trim(), at: Date.now() }, ...(store(key) || []).filter(x => x.sql !== sql.trim())].slice(0, 50));
      history();
    }
    function history() {
      const all = store(key) || [];
      fill(past, h("div.panel.pad.stack", h("h3", all.length ? "Earlier queries" : "Examples"), (all.length ? all.slice(0, 12).map(x => x.sql) : EXAMPLES[engine]).map(s => button(s.length > 90 ? s.slice(0, 90) + "…" : s, () => set(s), "link mono"))));
    }
    if (browse) left.append(browse(set));
    left.append(past);
    history();
    text.focus();
  };
}

function hiveTree(set) {
  const body = h("div"), box = h("div.panel.tree", h("div.row", { style: "padding:4px 12px" }, h("h3", "Tables"), button("Load", load, "push")), body);
  const lazy = (label, get, leaf) => { let kids; const twist = h("button.twist", { ariaLabel: "Open or close " + label }, "▸"), li = h("li", h("div", twist, h("button.name", { onclick: () => leaf ? leaf() : twist.click() }, label)));
    twist.onclick = async () => { if (kids) { kids.remove(); kids = null; twist.textContent = "▸"; return; } twist.textContent = "…"; try { kids = h("ul", await get()); } catch (e) { kids = h("ul", h("li.dim", e.message)); } li.append(kids); twist.textContent = "▾"; }; return li; };
  async function load() {
    fill(body, waiting("Asking Hive…"));
    try {
      const dbs = await api("hive/databases");
      fill(body, h("ul", dbs.map(db => lazy(db, async () => { const t = await api("hive/tables?" + q({ db })); return t.length ? t.map(table => lazy(table, async () => (await api("hive/columns?" + q({ db, table }))).map(c => h("li", h("div", { style: "padding:2px 8px" }, c.name, " ", h("span.dim", c.type)))), () => set(`SELECT * FROM \`${db}\`.\`${table}\` LIMIT 100`))) : h("li.dim", "No tables"); }))));
    } catch (e) { fill(body, h("div.note.bad", e.message)); }
  }
  return box;
}
export const hive = editor("hive", "Hive SQL", "Each query takes a few seconds to connect. Stop ends it at any time.", hiveTree);
export const sparkSql = editor("spark", "Spark SQL", "Reads Parquet, JSON and CSV files in HDFS directly. Spark needs 15 to 30 seconds to start for each run.");
