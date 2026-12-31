import { TOPICS, DAYS } from "./lib/options.js";
const $ = (id) => document.getElementById(id);
const picked = (name) => [...document.querySelectorAll(`input[name=${name}]:checked`)].map((i) => i.value);
let code = "";

function choice(name, type, [id, label, note]) {
  const l = document.createElement("label"), i = document.createElement("input"), s = document.createElement("span");
  l.className = "choice"; Object.assign(i, { type, name, value: id });
  const b = document.createElement(note ? "b" : "span"); b.textContent = label; s.append(b);
  if (note) { const n = document.createElement("small"); n.textContent = note; s.append(n); }
  l.append(i, s); return l;
}
$("topics").append(...TOPICS.map((t) => choice("topics", "checkbox", t)));
$("days").append(...DAYS.map((t) => choice("days", "checkbox", t)));

function fill({ kindle = "", topics = ["ai", "puzzle", "economics"], other = "", days = DAYS.map(([d]) => d) } = {}) {
  $("kindle").value = kindle; $("other").value = other; $("approved").checked = Boolean(kindle);
  for (const [name, values] of [["topics", topics], ["days", days]])
    for (const i of document.querySelectorAll(`input[name=${name}]`)) i.checked = values.includes(i.value);
  preview();
}
function daysText(d) {
  if (d.length === 7) return "Every day";
  const s = d.join(" ");
  if (s === "mon tue wed thu fri") return "Weekdays";
  if (s === "sat sun") return "Weekends";
  return DAYS.filter(([id]) => d.includes(id)).map(([, n]) => n).join(", ") || "No days yet";
}
function preview() {
  const topics = picked("topics"), names = ["Front page", ...TOPICS.filter(([id]) => topics.includes(id)).map(([, n]) => n)];
  $("p-topics").replaceChildren(...names.map((n) => Object.assign(document.createElement("li"), { textContent: n })));
  $("p-days").textContent = daysText(picked("days"));
}
function problem(field, message) {
  const box = $(`${field}-error`) ?? $("send-error"); box.textContent = message ?? "";
  const input = $(field) ?? document.querySelector(`input[name=${field}]`);
  if (!message) return input?.removeAttribute("aria-invalid");
  if ($(field)) input.setAttribute("aria-invalid", "true");
  input?.focus(); input?.scrollIntoView({ block: "center" });
}
const clear = () => ["code", "kindle", "approved", "days", "send"].forEach((f) => problem(f));
async function ask(path, data) {
  try {
    const r = await fetch(`/api/${path}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
    return { ok: r.ok, ...(await r.json()) };
  } catch { return { ok: false, field: "send", message: "This didn't go through. Check your connection and try again." }; }
}
async function busy(button, work) { button.disabled = true; try { return await work(); } finally { button.disabled = false; } }
function show(id, heading) {
  for (const s of ["code-form", "setup", "done"]) $(s).hidden = s !== id;
  $(heading).focus({ preventScroll: true }); $(id).scrollIntoView({ block: "start" });
}

$("code-form").addEventListener("submit", async (e) => {
  e.preventDefault(); clear();
  const typed = $("code").value.trim();
  if (!typed) return problem("code", "Enter your invite code.");
  const r = await busy(e.submitter ?? $("code-form").querySelector("button"), () => ask("check", { code: typed }));
  if (!r.ok) return problem("code", r.message);
  code = typed; $("sender").textContent = r.sender;
  fill(r.saved ?? {}); $("leave").hidden = !r.saved;
  $("send").textContent = r.saved ? "Save my choices" : "Start my paper";
  show("setup", "h-kindle");
});
$("setup").addEventListener("input", preview);
document.querySelectorAll("[data-days]").forEach((b) => b.addEventListener("click", () => {
  const d = b.dataset.days.split(" ");
  for (const i of document.querySelectorAll("input[name=days]")) i.checked = d.includes(i.value);
  preview();
}));
$("copy").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText($("sender").textContent); $("copy").textContent = "Copied"; }
  catch { getSelection().selectAllChildren($("sender")); $("copy").textContent = "Selected, now copy it"; }
  setTimeout(() => { $("copy").textContent = "Copy address"; }, 2500);
});
$("setup").addEventListener("submit", async (e) => {
  e.preventDefault(); clear();
  if (!$("kindle").value.trim()) return problem("kindle", "Enter your Kindle's email address from step 3.");
  if (!$("approved").checked) return problem("approved", "Do step 4 first. Without it, Amazon turns the paper away.");
  const data = { code, kindle: $("kindle").value, topics: picked("topics"), other: $("other").value, days: picked("days") };
  const r = await busy($("send"), () => ask("signup", data));
  if (!r.ok) return problem(r.field ?? "send", r.message ?? "This didn't go through. Try again.");
  $("h-done").textContent = "Your choices are saved";
  $("done-text").textContent = `Your first paper with these choices is planned for the morning of ${r.first}. Keep your Kindle on Wi-Fi. If nothing arrives that day, tell the person who invited you.`;
  $("send").textContent = "Save my choices"; $("leave").hidden = false;
  show("done", "h-done");
});
$("again").addEventListener("click", () => show("setup", "h-kindle"));
$("leave").addEventListener("click", async () => {
  if (!confirm("Stop your paper and delete your Kindle address and choices?")) return;
  const r = await busy($("leave"), () => ask("leave", { code }));
  if (!r.ok) return problem("send", r.message);
  $("h-done").textContent = "Your paper has stopped"; $("done-text").textContent = "Your details are deleted. Your code still works if you change your mind.";
  fill(); $("leave").hidden = true; $("send").textContent = "Start my paper"; show("done", "h-done");
});
fill();
// An invite link can carry the code after #. That part of a link is never sent to the server.
if (location.hash.length > 1) { $("code").value = decodeURIComponent(location.hash.slice(1)); history.replaceState(null, "", location.pathname); }
