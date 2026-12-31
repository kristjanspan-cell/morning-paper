import { body, json, readerFrom } from "../lib/core.js";
import { remove } from "../lib/store.js";
export async function POST(request) {
  const name = readerFrom((await body(request)).code);
  if (!name) return json({ message: "That code doesn't work any more." }, 403);
  await remove(name);
  return json({ ok: true });
}
