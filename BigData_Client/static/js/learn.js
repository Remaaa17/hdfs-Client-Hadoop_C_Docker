import { h, fill, api, act, button, head, store, toast, copy } from "./ui.js";
import { connect, typeIn } from "./terminal.js";
import { main } from "./main.js";

let book, shell; // the practice terminal stays open while you use other pages
const read = async () => book ??= await api("learn");
const done = () => new Set(store("learned") || []);
const finish = id => store("learned", [...done().add(id)]);
const folder = path => "#/hdfs" + path.split("/").map(encodeURIComponent).join("/");

export async function learn(box, ctx) {
  const { lessons } = await read();
  if (!ctx.alive()) return;
  const lesson = lessons.find(l => l.id === ctx.arg) || lessons.find(l => l.steps.some(s => !done().has(s.id))) || lessons[0];
  const nav = h("nav.lessons", { "aria-label": "Lessons" }), steps = h("div.panel"), screen = h("div.screens"), state = h("div.facts.dim"), next = h("div.row");
  const reopen = () => { shell?.close(); shell = null; terminal(); };
  fill(box, head("Learn HDFS", "Do each step in the terminal or in the GUI. Check looks at your own HDFS, so both ways count.",
    button("Create the practice files", b => act(b, () => api("learn/prepare", {}), v => v.made.length ? `Created ${v.made.join(", ")}` : "Everything is already there")),
    button("Forget my progress", () => { store("learned", []); draw(); })), nav, state,
    h("div.lesson", h("div.stack", h("div", h("h2", lesson.title), h("p.dim", lesson.goal)), h("p", lesson.about), steps, next),
      h("div.stack.practice", h("div.row", h("h2", "Practice terminal"), button("New terminal", reopen, "push")), screen)));

  function draw() {
    const have = done(), all = lessons.flatMap(l => l.steps), full = l => l.steps.every(s => have.has(s.id));
    fill(nav, lessons.map(l => h("button", { type: "button", class: full(l) ? "full" : "", "aria-current": l === lesson ? "page" : null, onclick: () => { location.hash = "#/learn/" + l.id; } }, l.title)));
    fill(state, `${all.filter(s => have.has(s.id)).length} of ${all.length} steps done`);
    fill(steps, lesson.steps.map(s => step(s, have.has(s.id))));
    const after = lessons[lessons.indexOf(lesson) + 1];
    fill(next, after && button("Next: " + after.title, () => { location.hash = "#/learn/" + after.id; }, full(lesson) ? "main" : ""));
  }
  function step(s, ok) {
    const answer = h("div.note", { hidden: true, role: "status" });
    const command = [h("code.same", s.cmd), h("div.row", button("Run", () => run(s), "main"), button("Copy", () => copy(s.cmd)))];
    const check = button("Check", async b => {
      const r = await act(b, () => api("learn/check", { step: s.id }));
      if (!r) return;
      if (r.ok) { finish(s.id); toast(r.message); draw(); }
      else { answer.hidden = false; answer.className = "note warn"; answer.textContent = r.message; }
    });
    return h("div.step", { class: ok ? "done" : "" }, h("h3", s.try ? "Your turn" : s.text), s.try && h("p", s.text),
      s.try ? h("details", h("summary", "Show the answer"), h("div.stack", command)) : command,
      s.gui && h("p.gui", h("b", "In the GUI: "), s.gui, s.link && [" ", h("a", { href: folder(s.link) }, "Open HDFS files")]),
      answer, h("div.row", s.check ? check : !ok && button("Mark as done", () => { finish(s.id); draw(); })));
  }
  function run(s) {
    if (!terminal()) return;
    shell.type(s.cmd + "\r");
    if (!s.check) { finish(s.id); draw(); }
  }
  function terminal() {
    const name = main("hdfs");
    if (shell?.ended || shell && shell.name !== name) { shell.close(); shell = null; }
    if (!name) { fill(screen, h("p", { style: "color:#a9c2c8;padding:14px" }, "HDFS has no container on this computer yet. The README shows how to create it.")); return false; }
    if (!shell) { fill(screen); shell = connect(name, screen); }
    else if (shell.el.parentNode !== screen) { fill(screen, shell.el); shell.fit(); }
    return true;
  }
  draw();
  terminal();
  const watch = new ResizeObserver(() => shell?.fit());
  watch.observe(screen);
  ctx.onLeave(() => watch.disconnect());
}

export async function commands(box, ctx) {
  const { guides } = await read();
  if (!ctx.alive()) return;
  const guide = guides.find(g => (g.tool || "docker") === ctx.arg) || guides[0];
  const list = h("div.stack"), name = guide.tool && main(guide.tool);
  const find = h("input", { type: "search", placeholder: "Search all tools", ariaLabel: "Search all tools", oninput: draw });
  const row = (g, r) => h("div.step", h("div", r.about), h("code.same", r.cmd), h("div.row", button("Copy", () => copy(r.cmd)),
    g.tool && main(g.tool) && button("Open in terminal", () => typeIn(main(g.tool), r.cmd)), r.gui && h("span", h("b", "In the GUI: "), r.gui)));
  function draw() {
    const text = find.value.trim().toLowerCase();
    if (text) {
      const hits = guides.flatMap(g => g.rows.filter(r => `${g.name} ${r.cmd} ${r.about}`.toLowerCase().includes(text)).map(r => [g, r]));
      return fill(list, h("div.panel", hits.length ? hits.map(([g, r]) => h("div", h("div.pad.dim", { style: "padding-bottom:0" }, g.name), row(g, r))) : h("div.empty", "No command matches this search.")));
    }
    fill(list, h("p", guide.about), guide.tool && !name && h("div.note", `${guide.name} has no container on this computer, so its commands can be read and copied but not run here.`),
      [...new Set(guide.rows.map(r => r.group))].map(g => h("div.stack", h("h2", g), h("div.panel", guide.rows.filter(r => r.group === g).map(r => row(guide, r))))));
  }
  fill(box, head("Command guide", "Open in terminal types the command for you. Read it, change it, then press Enter.", find),
    h("nav.lessons.plain", { "aria-label": "Tools" }, guides.map(g => h("button", { type: "button", "aria-current": g === guide ? "page" : null, onclick: () => { location.hash = "#/commands/" + (g.tool || "docker"); } }, g.name))), list);
  draw();
}
