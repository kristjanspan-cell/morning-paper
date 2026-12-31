import { createHmac, timingSafeEqual } from "node:crypto";
import { TOPICS, DAYS, MAX_OTHER } from "./options.js";

const env = (name) => { const v = process.env[name]; if (!v) throw new Error(`${name} is not set`); return v; };
export const json = (data, status = 200) => Response.json(data, { status, headers: { "Cache-Control": "no-store" } });
const same = (a, b) => { const x = Buffer.from(a), y = Buffer.from(b); return x.length === y.length && timingSafeEqual(x, y); };

// A code is a name plus a signature, such as ana-k3v9q2xm7d. It can only be made with INVITE_SECRET, on the owner's Mac.
const LETTERS = "23456789abcdefghjkmnpqrstvwxyz";
export function sign(name) {
  const bytes = createHmac("sha256", env("INVITE_SECRET")).update(`invite:${name}`).digest();
  return [...bytes.subarray(0, 10)].map((b) => LETTERS[b % LETTERS.length]).join("");
}
export function readerFrom(code) {
  const m = /^([a-z0-9]{1,20})-([a-z0-9]{10})$/.exec(String(code ?? "").trim().toLowerCase().replace(/\s+/g, ""));
  return m && same(m[2], sign(m[1])) ? m[1] : null;
}
export const isOwner = (request) => same(request.headers.get("authorization") ?? "", `Bearer ${env("OWNER_KEY")}`);
export const senderEmail = () => env("SENDER_EMAIL");

export async function body(request) {
  const text = await request.text();
  if (text.length > 4000) return {};
  try { const v = JSON.parse(text); return v && typeof v === "object" ? v : {}; } catch { return {}; }
}

// Returns { choices } or { field, message } for the first thing to fix.
export function readChoices(input) {
  const pick = (list, wanted) => list.map(([id]) => id).filter((id) => Array.isArray(wanted) && wanted.includes(id));
  const kindle = String(input.kindle ?? "").trim().toLowerCase();
  if (!/^[a-z0-9._+-]{1,64}@(free\.)?kindle\.com$/.test(kindle)) return { field: "kindle", message: "This address should end in @kindle.com. Copy it from the Amazon page in step 1." };
  const topics = pick(TOPICS, input.topics);
  // A suggestion for the owner to read. It is only ever a topic name: letters, numbers and simple punctuation, on one line.
  const other = String(input.other ?? "").replace(/[^\p{L}\p{N} ,.&'’()/+-]/gu, " ").replace(/\s+/g, " ").trim().slice(0, MAX_OTHER);
  const days = pick(DAYS, input.days);
  if (!days.length) return { field: "days", message: "Pick at least one day." };
  return { choices: { kindle, topics, other, days } };
}

// The first delivery day after today, in Slovenian time.
export function firstDay(days, now = new Date()) {
  for (let i = 1; i <= 7; i++) {
    const d = new Date(now.getTime() + i * 864e5);
    const day = new Intl.DateTimeFormat("en-GB", { weekday: "short", timeZone: "Europe/Ljubljana" }).format(d).toLowerCase();
    if (days.includes(day)) return new Intl.DateTimeFormat("en-GB", { weekday: "long", day: "numeric", month: "long", timeZone: "Europe/Ljubljana" }).format(d);
  }
}
