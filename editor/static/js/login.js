const $ = id => document.getElementById(id);
const say = t => $("status").textContent = t;
async function api(url, method = "GET", body) {
  const r = await fetch(url, {method, headers: {"Content-Type": "application/json"}, body: body && JSON.stringify(body)});
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof data.detail === "string" ? data.detail : r.statusText);
  return data;
}
async function load() {
  const d = await api("/api/servers");
  $("login").hidden = true;
  $("app").hidden = false;
  $("add").hidden = !d.admin;
  $("server").replaceChildren(...d.servers.map(n => new Option(n)));
  say("Signed in as " + d.user);
}
const run = fn => async e => {
  e.preventDefault();
  try { await fn(); } catch (err) { say(err.message); }
};
$("login").onsubmit = run(async () => {
  await api("/api/login", "POST", {username: $("gerritUser").value, password: $("gerritPass").value});
  $("gerritPass").value = "";
  await load();
});
$("connect").onsubmit = run(async () => {
  say("Connecting…");
  await api("/api/connect", "POST", {server: $("server").value, user: $("user").value, password: $("password").value});
  location.href = "/";
});
$("add").onsubmit = run(async () => {
  await api("/api/servers", "POST", {name: $("name").value, url: $("url").value, webtools: $("webtools").value});
  $("add").reset();
  await load();
});
$("remove").onclick = run(async () => {
  const n = $("server").value;
  if (!n || !confirm("Remove " + n + "?")) return;
  await api("/api/servers/" + encodeURIComponent(n), "DELETE");
  await load();
});
$("logout").onclick = run(async () => {
  await api("/api/logout", "POST");
  location.reload();
});
load().catch(() => {});
