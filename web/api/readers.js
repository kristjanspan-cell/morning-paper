import { isOwner, json } from "../lib/core.js";
import { everyone } from "../lib/store.js";
// For the owner's Mac only: who gets a paper, and with what in it.
export async function GET(request) {
  if (!isOwner(request)) return json({ message: "Not allowed" }, 401);
  return json(await everyone());
}
