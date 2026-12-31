import { body, firstDay, json, readChoices, readerFrom } from "../lib/core.js";
import { save } from "../lib/store.js";
export async function POST(request) {
  const input = await body(request), name = readerFrom(input.code);
  if (!name) return json({ field: "code", message: "That code doesn't work any more." }, 403);
  const { choices, field, message } = readChoices(input);
  if (!choices) return json({ field, message }, 400);
  await save(name, { ...choices, updated: new Date().toISOString() });
  return json({ first: firstDay(choices.days) });
}
