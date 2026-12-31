import test from "node:test";
import assert from "node:assert/strict";
process.env.INVITE_SECRET = "test-only"; process.env.OWNER_KEY = "test-owner";
const { sign, readerFrom, readChoices, firstDay, isOwner } = await import("./lib/core.js");
const good = { kindle: "Ana_12@kindle.com", topics: ["ai", "f1"], other: "", days: ["mon"] };

test("codes", () => {
  const code = `ana-${sign("ana")}`;
  assert.equal(readerFrom(code), "ana");
  assert.equal(readerFrom(` ${code.toUpperCase()} `), "ana");
  for (const bad of [`eva-${sign("ana")}`, "ana-aaaaaaaaaa", "ana", "", null, "../x-aaaaaaaaaa"]) assert.equal(readerFrom(bad), null);
});
test("choices", () => {
  assert.deepEqual(readChoices(good).choices, { ...good, kindle: "ana_12@kindle.com" });
  assert.equal(readChoices({ ...good, kindle: "ana@gmail.com" }).field, "kindle");
  assert.equal(readChoices({ ...good, kindle: "a@kindle.com.evil.com" }).field, "kindle");
  assert.deepEqual(readChoices({ ...good, topics: ["f1", "made-up", "../x"] }).choices.topics, ["f1"]);
  assert.equal(readChoices({ ...good, days: ["someday"] }).field, "days");
  assert.equal(readChoices({ ...good, other: "Vrtnarjenje <b>&\n\"x\"" }).choices.other, "Vrtnarjenje b & x");
  assert.equal(readChoices({ ...good, other: "a".repeat(500) }).choices.other.length, 60);
});
test("first paper", () => {
  const thursday = new Date("2026-12-31T14:00:00Z");
  assert.equal(firstDay(["fri"], thursday), "Friday 1 January");
  assert.equal(firstDay(["thu"], thursday), "Thursday 7 January");
});
test("owner", () => {
  assert.equal(isOwner(new Request("http://x", { headers: { authorization: "Bearer test-owner" } })), true);
  assert.equal(isOwner(new Request("http://x")), false);
});
