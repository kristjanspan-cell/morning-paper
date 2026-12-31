import { body, json, readerFrom, senderEmail } from "../lib/core.js";
import { load } from "../lib/store.js";
// Opens the form. The sender's address is shown only to people with a code.
export async function POST(request) {
  const name = readerFrom((await body(request)).code);
  if (!name) return json({ message: "That code doesn't work. Check it, or ask the person who invited you." }, 403);
  const saved = await load(name);
  return json({ sender: senderEmail(), saved: saved && { kindle: saved.kindle, topics: saved.topics, other: saved.other, days: saved.days } });
}
