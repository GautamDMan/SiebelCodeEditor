const $ = id => document.getElementById(id);
const say = t => $("status").textContent = t;
let editor, diff, current, server, proposal;
let loaded = {}, loadedKey = "", report = {}, timer;

// Check every method of the open object, including unpushed edits.
async function analyze() {
  if (!loadedKey) return;
  const key = loadedKey, scripts = {...loaded};
  if (current && key === current.key) scripts[current.method] = editor.getValue();
  const result = await api("/api/analyze", {method: "POST",
    headers: {"Content-Type": "application/json"}, body: JSON.stringify({scripts})});
  if (key !== loadedKey) return;
  report = result;
  showIssues();
}
function showIssues() {
  document.querySelectorAll(".method").forEach(b => {
    const n = (report[b.dataset.method] || []).length;
    b.textContent = b.dataset.method + (n ? " (" + n + ")" : " ✓");
  });
  const open = current && current.key === loadedKey;
  const issues = open ? report[current.method] || [] : [];
  if (editor.getModel()) monaco.editor.setModelMarkers(editor.getModel(), "escript", issues.map(i => {
    const line = Math.min(Math.max(i.line, 1), editor.getModel().getLineCount());
    return {startLineNumber: line, endLineNumber: line, startColumn: 1,
      endColumn: editor.getModel().getLineMaxColumn(line), message: i.rule + ": " + i.tip,
      severity: monaco.MarkerSeverity[{HIGH: "Error", MEDIUM: "Warning", LOW: "Info"}[i.sev]]};
  }));
  const el = (tag, text) => { const e = document.createElement(tag); e.textContent = text; return e; };
  $("issues").replaceChildren(...issues.map(i => {
    const d = document.createElement("details");
    d.className = i.sev;
    const s = el("summary", i.sev + " · line " + i.line + " · " + i.rule);
    s.onclick = () => editor.revealLineInCenter(i.line);
    d.append(s, el("p", i.tip));
    if (i.why) d.append(el("p", "Why: " + i.why));
    if (i.fix) d.append(el("p", "Fix: " + i.fix));
    return d;
  }));
  if (!issues.length) $("issues").textContent = open ? "No issues found by the checks." : "Open a method to see suggestions.";
}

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
  proposal = null;
  $("apply").hidden = true;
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
  document.querySelectorAll(".method").forEach(e => e.remove());
  loaded = scripts; loadedKey = JSON.stringify([ws, kind, name]); report = {};
  const key = loadedKey;
  for (const method of Object.keys(scripts))
  {
      const item = button(method, "method", () => {
        if (!discard()) return;
        closeDiff();
        current = null;
        editor.setValue(loaded[method]);
        current = {server, ws, kind, name, method, key, original: editor.getValue()};
        showIssues();
        analyze();
        say(ws + ": " + name + " / " + method);
      });
      item.dataset.method = method;
      box.append(item);
    }
  say(Object.keys(scripts).length + " methods in " + name);
  await analyze();
}
$("find").onclick = find;
$("search").onkeydown = e => { if (e.key === "Enter") find(); };
function showDiff(before, after) {
  $("editor").firstElementChild.style.display = "none";
  const holder = document.createElement("div");
  holder.style.height = "100%";
  $("editor").append(holder);
  diff = monaco.editor.createDiffEditor(holder, {automaticLayout: true, readOnly: true});
  diff.setModel({original: monaco.editor.createModel(before, "javascript"),
                 modified: monaco.editor.createModel(after, "javascript")});
  diff.onDidDispose(() => holder.remove());
  $("review").textContent = "Back to editing";
}
// Compare the open object with one in another workspace (read-only).
$("compare").onclick = async () => {
  if (!loadedKey) return say("Open an object first");
  const [ws, kind, name] = JSON.parse(loadedKey);
  const otherWs = (prompt("Compare " + name + " (" + ws + ") with which workspace?", "MAIN") || "").trim();
  if (!otherWs) return;
  const otherName = (prompt("Object name in " + otherWs, name) || "").trim();
  if (!otherName) return;
  const key = loadedKey, mine = {...loaded};
  if (current && current.key === key) mine[current.method] = editor.getValue();
  say("Comparing…");
  const theirs = await api("/api/scripts?" + new URLSearchParams({ws: otherWs, kind, name: otherName}));
  if (key !== loadedKey) return;
  if (!Object.keys(theirs).length) return say("No scripts found for " + otherName + " in " + otherWs);
  const norm = s => (s || "").replace(/\r\n/g, "\n").trimEnd();
  const rows = [...new Set([...Object.keys(mine), ...Object.keys(theirs)])].sort().map(method => {
    const state = !(method in theirs) ? "only in " + ws : !(method in mine) ? "only in " + otherWs
      : norm(mine[method]) === norm(theirs[method]) ? "same" : "different";
    return {method, state};
  });
  const show = method => {
    closeDiff();
    showDiff(norm(theirs[method]), norm(mine[method]));
    say("Left: " + otherWs + " / " + otherName + "   Right: " + ws + " / " + name + "   Method: " + method);
  };
  const title = document.createElement("p");
  title.textContent = ws + " compared with " + otherWs;
  $("issues").replaceChildren(title, ...rows.map(r =>
    button(r.method + " · " + r.state, r.state === "same" ? "same" : "changed", () => show(r.method))));
  const first = rows.find(r => r.state !== "same");
  if (first) show(first.method);
  else say("No differences found");
};
$("review").onclick = () => {
  if (diff) return closeDiff();
  if (!current) return say("Open a method first");
  showDiff(current.original, editor.getValue());
};
async function askAI(mode) {
  if (!current) return say("Open a method first");
  const instruction = mode === "change" ? (prompt("What should change in this script?") || "").trim() : "";
  if (mode === "change" && !instruction) return;
  closeDiff();
  const target = current, script = editor.getValue();
  const findings = (current.key === loadedKey ? report[current.method] || [] : [])
    .map(i => "line " + i.line + ": " + i.rule);
  say("Asking the local model…");
  $("aireview").disabled = $("aifix").disabled = $("aichange").disabled = true;
  try {
    const {text} = await api("/api/ai", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({mode, script, findings, instruction})});
    if (current !== target || editor.getValue() !== script) return say("The script changed, so the AI answer was discarded.");
    if (mode === "review") {
      const pre = document.createElement("pre");
      pre.style.whiteSpace = "pre-wrap";
      pre.textContent = text;
      $("issues").replaceChildren(pre);
      return say("AI review ready. Check it before acting on it.");
    }
    closeDiff();
    showDiff(script, text);
    proposal = text;
    $("apply").hidden = false;
    say("Compare the proposed fix, then Apply AI fix or Back to editing.");
  } finally {
    $("aireview").disabled = $("aifix").disabled = $("aichange").disabled = false;
  }
}
$("aireview").onclick = () => askAI("review");
$("aifix").onclick = () => askAI("fix");
$("aichange").onclick = () => askAI("change");
$("apply").onclick = () => {
  const code = proposal;
  closeDiff();
  editor.setValue(code);
  say("Applied to the editor. Nothing is pushed yet.");
};
$("push").onclick = async () => {
  if (!dirty()) return say("Nothing to push");
  if (!confirm("Push " + current.method + " to " + current.ws + "?")) return;
  const script = editor.getValue();
  await api("/api/script", {method: "PUT", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({...current, script})});
  current.original = script;
  loaded[current.method] = script;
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
  editor.onDidChangeModelContent(() => { clearTimeout(timer); timer = setTimeout(analyze, 600); });
  const cfg = await api("/api/config");
  server = cfg.server;
  $("server").textContent = server + " (switch)";
  cfg.types.forEach(t => $("kind").add(new Option(t)));
  if (cfg.workspace.url) { $("tools").href = cfg.workspace.url; $("tools").hidden = false; }
});
