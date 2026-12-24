import { typeIn } from "./terminal.js";
import { main } from "./main.js";
import { copy, h, fill, api, act, ask, button, bytes, num, count, when, head, dialog, confirm, confirmName, table, toast, q, tag } from "./ui.js";

const go = path => { location.hash = "#/hdfs/" + path.split("/").filter(Boolean).map(encodeURIComponent).join("/"); };
const RM = "This command deletes for good, unless trash is on in Hadoop's settings. The GUI kept a copy in HDFS trash.";
const parent = p => p.replace(/\/[^/]*$/, "") || "/";
const join = (a, b) => (a === "/" ? "" : a) + "/" + b;
// A path as the terminal needs it: HDFS reads * ? [ ] { } as patterns, and the shell reads spaces and quotes
export const sh = p => { p = p.replace(/[\\*?[\]{}]/g, "\\$&"); return /^[\w\/.:=@%+,-]+$/.test(p) ? p : "'" + p.replaceAll("'", "'\\''") + "'"; };
const dfs = (what, ...paths) => `hdfs dfs -${what} ${paths.map(sh).join(" ")}`;
const remove1 = i => dfs(i.dir ? "rm -r" : "rm", i.path);
// The strip that shows the last action as a command
export function strip() {
  const code = h("code"), note = h("div.dim"), box = h("div.same-strip", h("span.dim", "In the terminal"), code, h("div.row", button("Copy", () => copy(code.textContent)), button("Open in terminal", () => typeIn(main("hdfs"), code.textContent))), note);
  return { box, say(text, about = "") { code.textContent = text; note.textContent = about; note.hidden = !about; } };
}
const open = new Set(["/"]);          // folders open in the tree, kept while you move around
const uploads = h("div.panel.uploads", { hidden: true });

export async function files(box, ctx) {
  const path = "/" + ctx.arg.split("/").filter(Boolean).join("/");
  let items = [], chosen = new Map(), last = null, find = "";
  const tree = h("div.panel.tree"), list = h("div.panel"), bar = h("div.row"), facts = h("div.facts.dim"), health = h("div");
  const search = h("input", { type: "search", placeholder: "Filter this folder", oninput: e => { find = e.target.value.toLowerCase(); draw(); } });
  const pickFile = h("input", { type: "file", multiple: true, hidden: true, onchange: e => { send([...e.target.files]); e.target.value = ""; } });
  const same = strip();
  same.say(dfs("ls", path));
  const crumbs = h("nav.crumbs", { "aria-label": "Path" }, button("/", () => go("/"), "link"), path.split("/").filter(Boolean).map((p, i, a) => [i > 0 && "/", button(p, () => go("/" + a.slice(0, i + 1).join("/")), "link")]));
  const right = h("div.stack", h("div.row", crumbs, h("span.push"), search), bar, same.box, uploads, list, facts);
  fill(box, head("HDFS files", null, button("New folder", newFolder), button("Upload", () => pickFile.click(), "main"), pickFile), health, h("div.split", tree, right));

  for (let p = path; ; p = parent(p)) { open.add(p); if (p === "/") break; }
  api("hdfs/health").then(s => ctx.alive() && fill(health, s.safemode && h("div.note.warn", "HDFS is in safe mode: you can read, but not change anything. It normally ends about a minute after starting."),
    s.missing > 0 && h("div.note.bad", `${count(s.missing, "block")} of data cannot be found. Check that the DataNode is running.`),
    s.live === 0 && h("div.note.bad", "No DataNode is connected, so file contents cannot be read or written."),
    h("div.facts", h("span", "Used ", h("b", bytes(s.used))), h("span", "Free ", h("b", bytes(s.free))), h("span", "Files and folders ", h("b", num(s.files)))))).catch(() => { });

  async function load() {
    const d = await api("hdfs/list?" + q({ path }));
    if (!ctx.alive()) return;
    items = d.items.sort((a, b) => b.dir - a.dir || a.name.localeCompare(b.name, "en", { numeric: true }));
    chosen = new Map([...chosen].filter(([k]) => items.some(i => i.path === k)));
    draw();
    api("hdfs/summary?" + q({ path })).then(s => ctx.alive() && fill(facts, h("span", "This folder with everything in it: ", h("b", count(s.files, "file")), ", ", h("b", bytes(s.size))),
      s.small_files && h("span", tag("many small files", "warn"), ` The average is ${bytes(s.average)}. Files this small make HDFS and Spark slower.`))).catch(() => { });
  }
  const shown = () => items.filter(i => i.name.toLowerCase().includes(find));
  function choose(item, e) {
    const all = shown();
    if (e.shiftKey && last) { const [a, b] = [all.findIndex(i => i.path === last), all.indexOf(item)].sort((x, y) => x - y); all.slice(Math.max(a, 0), b + 1).forEach(i => chosen.set(i.path, i)); }
    else if (e.ctrlKey || e.metaKey) chosen.has(item.path) ? chosen.delete(item.path) : chosen.set(item.path, item);
    else chosen = new Map([[item.path, item]]);
    last = item.path; draw();
    if (chosen.size === 1) { const one = [...chosen.values()][0]; same.say(dfs(one.dir ? "ls" : "cat", one.path)); }
  }
  function draw() {
    const c = [...chosen.values()], one = c.length === 1 && c[0];
    fill(bar, c.length ? [h("b", one ? one.name : `${c.length} chosen`), one && !one.dir && [button("Preview", () => preview(one)), download(one)],
      one && [button("Rename", () => rename(one)), button("Access", () => access(one))], button("Move", () => moveTo(c)), button("Delete", () => remove(c), "danger")]
      : h("span.dim", "Drop files here to upload. Click a row to choose it; hold Ctrl or Shift to choose several."));
    fill(list, table([
      { label: "Name", wrap: true, show: i => button(i.dir ? i.name + "/" : i.name, () => i.dir ? go(i.path) : preview(i), "link") },
      { label: "Size", num: true, value: i => i.dir ? -1 : i.size, show: i => i.dir ? "" : bytes(i.size) },
      { label: "Changed", value: i => i.modified, show: i => when(i.modified) }, { label: "Owner", value: i => i.owner },
      { label: "Permission", value: i => i.permission, show: i => h("span.mono", i.permission) }], shown(),
      { pick: choose, picked: i => chosen.has(i.path), empty: find ? "No name matches this filter." : "This folder is empty. Drop files here to upload them." }));
  }
  const download = i => h("a.button", { href: "/api/hdfs/download?" + q({ path: i.path }), download: i.name }, "Download");
  const changed = async text => { toast(text); chosen.clear(); await load(); drawTree(); };

  function newFolder() { ask("New folder", { fields: [{ name: "name", label: "Name" }], go: "Create folder", command: v => dfs("mkdir", join(path, v.name.trim() || "NAME")), submit: async v => { await api("hdfs/mkdir", { folder: path, name: v.name }); changed(`Created ${v.name}`); same.say(dfs("mkdir", join(path, v.name.trim()))); } }); }
  function rename(i) { ask("Rename", { fields: [{ name: "name", label: "New name", value: i.name }], go: "Rename", command: v => dfs("mv", i.path, join(path, v.name.trim() || "NAME")), submit: async v => { if (!v.name.trim() || /[/:\\]/.test(v.name)) throw new Error("A name cannot be empty or contain / \\ or :"); await api("hdfs/move", { from: i.path, to: join(path, v.name.trim()) }); changed(`Renamed to ${v.name.trim()}`); same.say(dfs("mv", i.path, join(path, v.name.trim())), "Renaming is a move inside the same folder."); } }); }
  function moveTo(c) { ask(c.length === 1 ? `Move ${c[0].name}` : `Move ${c.length} items`, { fields: [{ name: "to", label: "To folder", value: path, hint: "The full path of a folder that exists." }], go: "Move", command: v => dfs("mv", ...c.map(i => i.path), v.to || "/"), submit: async v => {
    const t = await api("hdfs/exists?" + q({ path: v.to })); if (!t.item?.dir) throw new Error("There is no folder with this path.");
    for (const i of c) await api("hdfs/move", { from: i.path, to: join(v.to.replace(/\/+$/, "") || "/", i.name) });
    changed("Moved"); same.say(dfs("mv", ...c.map(i => i.path), v.to));
  } }); }
  function remove(c) { const n = c.length === 1 ? c[0].name : `${c.length} items`; confirm(`Delete ${n}?`, "It moves to HDFS trash, where you can restore it. The terminal command below deletes for good, unless trash is on in Hadoop's settings.", "Move to trash", async () => { try { for (const i of c) await api("hdfs/trash", { path: i.path }); } catch (e) { load(); throw e; } changed(`Moved ${n} to the trash`); same.say(c.map(remove1).join(" && "), RM); }, true, () => c.map(remove1).join("\n")); }
  const own = (i, v) => [v.permission !== i.permission && dfs("chmod " + sh(v.permission), i.path), (v.owner !== i.owner || v.group !== i.group) && dfs("chown " + sh(`${v.owner}:${v.group}`), i.path)].filter(Boolean);
  function access(i) { ask(`Access to ${i.name}`, { fields: [{ name: "permission", label: "Permission", value: i.permission, hint: "Owner, group, others. 755: everyone reads, only the owner writes." }, { name: "owner", label: "Owner", value: i.owner }, { name: "group", label: "Group", value: i.group }], command: v => own(i, v).join("\n") || "Change a value to see the command.", submit: async v => {
    await api("hdfs/access", { path: i.path, permission: v.permission !== i.permission ? v.permission : null, owner: v.owner !== i.owner ? v.owner : null, group: v.group !== i.group ? v.group : null }); changed("Access changed"); if (own(i, v).length) same.say(own(i, v).join(" && ")); } }); }

  // upload
  let depth = 0;
  const has = e => [...e.dataTransfer.types].includes("Files");
  right.addEventListener("dragenter", e => { if (has(e)) { e.preventDefault(); depth++; list.classList.add("drop"); } });
  right.addEventListener("dragover", e => { if (has(e)) e.preventDefault(); });
  right.addEventListener("dragleave", e => { if (has(e) && --depth <= 0) { depth = 0; list.classList.remove("drop"); } });
  right.addEventListener("drop", e => { if (!has(e)) return; e.preventDefault(); depth = 0; list.classList.remove("drop");
    const parts = [...e.dataTransfer.items].map(i => ({ dir: i.webkitGetAsEntry?.()?.isDirectory, file: i.getAsFile() }));
    if (parts.some(p => p.dir)) toast("Folders are skipped. Open the folder on your computer and drop its files.", true);
    send(parts.filter(p => !p.dir && p.file).map(p => p.file)); });
  async function send(all) {
    for (const f of all) {
      let overwrite = false;
      try {
        const old = (await api("hdfs/exists?" + q({ path: join(path, f.name) }))).item;
        if (old?.dir) { toast(`${f.name} is already the name of a folder here.`, true); continue; }
        if (old) { overwrite = await replace(f, old); if (!overwrite) continue; }
      } catch (e) { toast(e.message, true); continue; }
      const ok = await upload(path, f, overwrite);
      if (ok && ctx.alive()) { same.say(dfs(overwrite ? "put -f" : "put", "/tmp/" + f.name, join(path, f.name)), `The terminal sees the container's disk, not yours. First copy the file there, in PowerShell: docker cp "${f.name}" ${main("hdfs") || "namenode"}:/tmp/`); await load().catch(() => { }); }
    }
  }
  const replace = (f, old) => new Promise(done => { let yes = false; const d = confirm(`Replace ${f.name}?`, `A file with this name is already here: ${bytes(old.size)}, changed ${when(old.modified)}. The new one is ${bytes(f.size)}. The old file moves to the trash.`, "Replace", async () => { yes = true; }); d.addEventListener("close", () => done(yes)); });

  // tree
  async function drawTree() { const ul = await branch("/"); if (ctx.alive()) fill(tree, ul && h("ul", node("/", "/", ul))); }
  function node(p, label, kids) {
    const li = h("li"), twist = h("button.twist", { ariaLabel: "Open or close " + label }, open.has(p) ? "▾" : "▸");
    twist.onclick = async () => { if (open.has(p) && kids) { open.delete(p); kids.remove(); kids = null; } else { open.add(p); kids = await branch(p); if (kids) li.append(kids); } twist.textContent = open.has(p) ? "▾" : "▸"; };
    li.append(h("div", twist, h("button.name", { class: p === path ? "here" : "", title: p, onclick: () => go(p) }, label)));
    if (kids) li.append(kids);
    return li;
  }
  async function branch(p) {
    let dirs;
    try { dirs = (await api("hdfs/list?" + q({ path: p }))).items.filter(i => i.dir); } catch { return h("ul"); }
    dirs.sort((a, b) => a.name.localeCompare(b.name, "en", { numeric: true }));
    const nodes = await Promise.all(dirs.slice(0, 200).map(async d => node(d.path, d.name, open.has(d.path) ? await branch(d.path) : null)));
    return h("ul", nodes, dirs.length > 200 && h("li.dim", `and ${dirs.length - 200} more`));
  }
  await load();
  drawTree();
}

function upload(folder, file, overwrite) {
  return new Promise(done => {
    const fillBar = h("i", { style: "width:0" }), note = h("span.dim.num", "0%"), x = new XMLHttpRequest();
    const stop = button("Cancel", () => x.abort());
    const row = h("div.up", h("span", file.name), h("div.bar", fillBar), note, stop);
    uploads.append(row); uploads.hidden = false;
    const end = (text, ok) => { if (text) { toast(text, !ok); } row.remove(); uploads.hidden = !uploads.children.length; done(ok); };
    x.upload.onprogress = e => { const p = e.total ? e.loaded / e.total * 100 : 100; fillBar.style.width = p + "%"; note.textContent = p >= 100 ? "saving" : Math.floor(p) + "%"; };
    x.onload = () => { let d = {}; try { d = JSON.parse(x.responseText); } catch { } end(x.status === 200 ? `Uploaded ${file.name}` : d.error || `Upload of ${file.name} failed.`, x.status === 200); };
    x.onerror = () => end(`Upload of ${file.name} was interrupted. Nothing was saved.`, false);
    x.onabort = () => end(`Cancelled ${file.name}. Nothing was saved.`, true);
    x.open("POST", "/api/hdfs/upload?" + q({ folder, name: file.name, overwrite: overwrite ? 1 : "" }));
    x.setRequestHeader("X-BDC", "1");
    x.send(file);
  });
}

function preview(i) {
  dialog(i.name, close => {
    const body = h("div", h("div.wait", "Reading…"));
    const load = async n => { try {
      const p = await api("hdfs/preview?" + q({ path: i.path, bytes: n }));
      fill(body, p.binary ? h("div.empty", h("p", /parquet|orc/i.test(i.name) ? "This file is stored in columns, so it cannot be shown as text. Spark SQL can read it." : "This file is not text.")) : i.size === 0 ? h("div.empty", "This file is empty.") : h("pre.log", p.text),
        p.more && h("div.row", h("span.dim", `The first ${bytes(n)}.`), n < 1048576 && button("Show more", () => load(1048576))));
    } catch (e) { fill(body, h("div.note.bad", e.message)); } };
    load(65536);
    const kind = (i.name.replace(/\.gz$/, "").match(/\.(parquet|orc|json|csv)$/i) || [])[1]?.toLowerCase();
    return h("div.in", h("div.row", h("h2", i.name)), h("p.dim.mono", i.path), h("div.facts", h("span", bytes(i.size)), h("span", when(i.modified)), h("span", count(i.replication, "copy", "copies"))),
      h("div.field", h("span.dim", "The same in the terminal"), h("code.same", dfs(/\.gz$/.test(i.name) ? "text" : "cat", i.path) + "\n" + dfs("get", i.path, "/tmp/"))),
      body, h("div.row", h("a.button", { href: "/api/hdfs/download?" + q({ path: i.path }), download: i.name }, "Download"),
        kind && button("Query with Spark SQL", () => { sessionStorage.sparkQuery = `SELECT * FROM ${kind}.\`hdfs://namenode:9000${i.path}\` LIMIT 100`; close(); location.hash = "#/sparksql"; }), button("Close", close, "push")));
  }, { wide: true });
}

export async function trash(box, ctx) {
  const list = h("div.panel"), empty = button("Empty trash", () => confirmName("Empty the trash?", "Everything in this trash is deleted from HDFS for good.", "empty", "Delete for good", async () => { await api("hdfs/erase", { all: true }); load(); }), "danger");
  fill(box, head("HDFS trash", "Files and folders deleted or replaced with this client. They use space until you delete them for good.", empty), list);
  async function load() {
    const rows = await api("hdfs/trash");
    if (!ctx.alive()) return;
    empty.disabled = !rows.length;
    fill(list, table([{ label: "Was here", value: r => r.original, wrap: true }, { label: "Size", num: true, value: r => r.size, show: r => r.dir ? "folder" : bytes(r.size) }, { label: "Deleted", value: r => r.deleted, show: r => when(r.deleted) },
      { label: "", show: r => h("div.row", button("Restore", b => act(b, () => api("hdfs/restore", { box: r.box }), v => `Restored ${v.path}`).then(load)), button("Delete for good", () => confirm(`Delete ${r.name} for good?`, `${r.original} cannot be restored after this.`, "Delete for good", async () => { await api("hdfs/erase", { box: r.box }); load(); }), "danger")) }], rows, { empty: "The trash is empty." }));
  }
  await load();
}
