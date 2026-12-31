// Where sign-ups are kept: a private Vercel Blob store online, a local file while testing.
import { readFile, writeFile } from "node:fs/promises";
const file = process.env.LOCAL_STORE;
const blob = () => import("@vercel/blob");
const local = async () => { try { return JSON.parse(await readFile(file, "utf8")); } catch { return {}; } };
const path = (name) => `readers/${name}.json`;

export async function load(name) {
  if (file) return (await local())[name] ?? null;
  const r = await (await blob()).get(path(name), { access: "private", useCache: false });
  return r?.stream ? JSON.parse(await new Response(r.stream).text()) : null;
}
export async function save(name, data) {
  if (file) { const all = await local(); all[name] = data; return writeFile(file, JSON.stringify(all, null, 1)); }
  await (await blob()).put(path(name), JSON.stringify(data), { access: "private", allowOverwrite: true, contentType: "application/json" });
}
export async function remove(name) {
  if (file) { const all = await local(); delete all[name]; return writeFile(file, JSON.stringify(all, null, 1)); }
  await (await blob()).del(path(name));
}
export async function everyone() {
  if (file) return local();
  const { list } = await blob(), out = {};
  let cursor;
  do {
    const page = await list({ prefix: "readers/", cursor });
    for (const b of page.blobs) { const name = b.pathname.slice(8, -5); out[name] = await load(name); }
    cursor = page.hasMore ? page.cursor : undefined;
  } while (cursor);
  return out;
}
