const $ = id => document.getElementById(id);
const say = t => $("status").textContent = t;
let editor, diff, current, server;

async function api(url, options) {
  const r = await fetch(url, options), body = await r.json().catch(() => ({}));
  if (r.status === 401) location.href = "/login";
  if (!r.ok) { const m = typeof body.detail === "string" ? body.detail : r.statusText; say(m); throw new Error(m); }
  return body;
}
const dirty = () => current && editor.getValue() !== current.original;
const discard = () => !dirty() || confirm("Discard unpushed changes?");

function button(text, cls, fn) {
  const b = document.createElement("button");
  b.textContent = text; b.className = cls; b.onclick = fn;
  return b;
}
function closeDiff() {
  if (!diff) return;
  const models = diff.getModel();
  diff.dispose(); models.original.dispose(); models.modified.dispose(); diff = null;
  $("editor").firstElementChild.style.display = "";
  $("review").textContent = "Review changes";
}
async function find() {
  const q = new URLSearchParams({ws: $("ws").value.trim(), kind: $("kind").value, search: $("search").value});
  say("Searching…");
  const names = await api("/api/objects?" + q);
  $("list").replaceChildren(...names.map(n => {
    const box = document.createElement("div");
    box.append(button(n, "", () => open(box, q.get("ws"), q.get("kind"), n)));
    return box;
  }));
  say(names.length + " objects (first 100 at most)");
}
async function open(box, ws, kind, name) {
  say("Pulling " + name + "…");
  const scripts = await api("/api/scripts?" + new URLSearchParams({ws, kind, name}));
  box.querySelectorAll(".method").forEach(e => e.remove());
  for (const [method, code] of Object.entries(scripts))
    box.append(button(method, "method", () => {
      if (!discard()) return;
      closeDiff();
      editor.setValue(code);
      current = {server, ws, kind, name, method, original: editor.getValue()};
      say(ws + ": " + name + " / " + method);
    }));
  say(Object.keys(scripts).length + " methods in " + name);
}
$("find").onclick = find;
$("search").onkeydown = e => { if (e.key === "Enter") find(); };
$("review").onclick = () => {
  if (diff) return closeDiff();
  if (!current) return say("Open a method first");
  $("editor").firstElementChild.style.display = "none";
  const holder = document.createElement("div");
  holder.style.height = "100%";
  $("editor").append(holder);
  diff = monaco.editor.createDiffEditor(holder, {automaticLayout: true, readOnly: true});
  diff.setModel({original: monaco.editor.createModel(current.original, "javascript"),
                 modified: monaco.editor.createModel(editor.getValue(), "javascript")});
  diff.onDidDispose(() => holder.remove());
  $("review").textContent = "Back to editing";
};
$("push").onclick = async () => {
  if (!dirty()) return say("Nothing to push");
  if (!confirm("Push " + current.method + " to " + current.ws + "?")) return;
  const script = editor.getValue();
  await api("/api/script", {method: "PUT", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({...current, script})});
  current.original = script;
  closeDiff();
  say("Pushed. Reopen the object to refresh the method list.");
  $("list").querySelectorAll(".method").forEach(e => e.remove());
};
window.onbeforeunload = e => { if (dirty()) e.preventDefault(); };

require.config({paths: {vs: "https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.52.2/min/vs"}});
require(["vs/editor/editor.main"], async () => {
  monaco.languages.typescript.javascriptDefaults.setDiagnosticsOptions({noSemanticValidation: true, noSyntaxValidation: true});
  const host = document.createElement("div");
  host.style.height = "100%";
  $("editor").append(host);
  editor = monaco.editor.create(host, {language: "javascript", automaticLayout: true,
    theme: matchMedia("(prefers-color-scheme: dark)").matches ? "vs-dark" : "vs"});
  const cfg = await api("/api/config");
  server = cfg.server;
  $("server").textContent = server + " (switch)";
  cfg.types.forEach(t => $("kind").add(new Option(t)));
  if (cfg.workspace.url) { $("tools").href = cfg.workspace.url; $("tools").hidden = false; }
});
