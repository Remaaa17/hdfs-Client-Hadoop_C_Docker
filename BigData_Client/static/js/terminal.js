import { h, fill, api, button, toast } from "./ui.js";
// Terminals stay open while you use other pages.
const tabs = [];
let here = null, root, bar, screens, picker;

export async function terminals(box, wanted) {
  if (!root) {
    root = box; bar = h("div.tabs"); screens = h("div.screens"); picker = h("select", { ariaLabel: "Container" });
    fill(box, h("div.row", h("h1", "Terminal"), h("span.push"), picker, button("Open", () => open(picker.value), "main")), bar, screens);
    new ResizeObserver(() => here?.fit()).observe(screens);
  }
  try {
    const o = await api("overview"), up = [...o.tools.flatMap(t => t.containers), ...o.other].filter(c => c.running).map(c => c.name);
    const old = picker.value;
    fill(picker, up.map(n => h("option", { value: n, selected: n === old }, n)));
    if (wanted) { history.replaceState(null, "", "#/terminal"); up.includes(wanted) ? open(wanted) : toast(`${wanted} is not running.`, true); }
    else if (!tabs.length) fill(screens, h("p", { style: "color:#a9c2c8;padding:14px" }, up.length ? "Choose a container and press Open. Each one gets its own tab, with no time limit." : "No container is running. Start one on the Containers page."));
    else show(here);
  } catch (e) { toast(e.message, true); }
}
function draw() {
  fill(bar, tabs.map(t => h("div.tab", { class: t === here ? "here" : "" }, h("button", { onclick: () => show(t), "aria-pressed": t === here }, t.name + (t.ended ? " (ended)" : "")), h("button", { ariaLabel: "Close " + t.name, onclick: () => shut(t) }, "×"))));
}
function show(t) { here = t; tabs.forEach(x => { x.el.hidden = x !== t; }); draw(); if (t) { t.fit(); t.x.focus(); } }
function shut(t) { t.close(); tabs.splice(tabs.indexOf(t), 1); show(tabs.at(-1) || null); }

function open(name) {
  if (!name) return;
  if (!tabs.length) fill(screens);
  tabs.forEach(t => { t.el.hidden = true; });
  const t = connect(name, screens, draw);
  tabs.push(t); show(t);
  return t;
}
// Opens the terminal page and types a command there. Enter is left to the student.
export async function typeIn(name, text) {
  if (!name) return toast("This tool has no container on this computer yet.", true);
  location.hash = "#/terminal";
  if (!root) await terminals(document.getElementById("terminals"));
  const t = tabs.find(t => t.name === name && !t.ended) || open(name);
  show(t); t.type(text);
}

// A terminal in a container, drawn inside host
export function connect(name, host, changed = () => { }) {
  const el = h("div.screen"), x = new Terminal({ fontFamily: '"Cascadia Mono",Consolas,"DejaVu Sans Mono",monospace', fontSize: 14, cursorBlink: true, scrollback: 10000, theme: { background: "#0c2026", foreground: "#dbe8ea", cursor: "#f3c623", selectionBackground: "#2f5b66" } });
  const fit = new FitAddon.FitAddon();
  x.loadAddon(fit); host.append(el); x.open(el); fit.fit();
  const ws = new WebSocket(`ws://${location.host}/api/terminal/${encodeURIComponent(name)}?rows=${x.rows}&cols=${x.cols}`);
  ws.binaryType = "arraybuffer";
  let mode = null, line = "", timer, size = "", ready = false, early = "";
  const send = m => ws.readyState === 1 && ws.send(JSON.stringify(m));
  const input = d => {
    if (mode !== "basic") return send({ in: d });
    for (const c of d) {
      if (c === "\r") { x.write("\r\n"); send({ in: line + "\n" }); line = ""; }
      else if (c === "\x7f") { if (line) { line = line.slice(0, -1); x.write("\b \b"); } }
      else if (c === "\x03") { line = ""; x.write("^C\r\n"); send({ interrupt: true }); }
      else if (c >= " ") { line += c; x.write(c); }
    }
  };
  // text typed for the student waits until the shell has shown its prompt
  const t = { name, el, x, ws, type(d) { if (ready) input(d); else early += d; x.focus(); }, close() { ws.close(); x.dispose(); el.remove(); }, fit() { if (el.hidden || !el.offsetParent) return; fit.fit(); const s = x.rows + "x" + x.cols; if (s === size) return; size = s; clearTimeout(timer); timer = setTimeout(() => send({ resize: [x.rows, x.cols] }), 400); } };
  let first = new Uint8Array();
  ws.onmessage = e => {
    let d = new Uint8Array(e.data);
    if (!mode) { // the first line says what kind of terminal this container can give
      first = new Uint8Array([...first, ...d]); const n = first.indexOf(10);
      if (n < 0) return;
      const said = new TextDecoder().decode(first.slice(0, n)); mode = said.replace("\x01", ""); d = first.slice(n + 1);
      if (mode === "basic") { x.options.convertEol = true; x.write("\x1b[33mThis container has only a simple terminal: Tab and full-screen programs do not work.\x1b[0m\r\n"); }
    }
    x.write(d);
    if (!ready && d.length) { ready = true; setTimeout(() => { if (early) input(early); early = ""; }, 300); }
  };
  ws.onclose = () => { t.ended = true; x.write("\r\n\x1b[33mThis terminal has ended.\x1b[0m\r\n"); changed(); };
  x.onData(input);
  // Ctrl+C copies when text is selected, otherwise it stops the program. Ctrl+V pastes.
  x.attachCustomKeyEventHandler(e => { if (e.type !== "keydown" || !e.ctrlKey) return true; if (e.code === "KeyC" && x.hasSelection()) { navigator.clipboard.writeText(x.getSelection()); x.clearSelection(); return false; } return e.code !== "KeyV"; });
  return t;
}
