// Local test server: node dev.mjs, then open http://localhost:8790. Uses made-up keys and a file instead of Vercel.
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
Object.assign(process.env, { INVITE_SECRET: "test-only", OWNER_KEY: "test-owner", SENDER_EMAIL: "paper@example.com", LOCAL_STORE: process.env.LOCAL_STORE ?? `${tmpdir()}/morning-paper-test.json` });
const { sign } = await import("./lib/core.js");
const types = { html: "text/html", js: "text/javascript", css: "text/css" };
const PORT = process.env.PORT ?? 8790;
createServer(async (req, res) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);
  const send = (status, type, data) => { res.writeHead(status, { "Content-Type": `${type}; charset=utf-8`, "Content-Security-Policy": "default-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'" }); res.end(data); };
  const api = /^\/api\/(check|signup|leave|readers)$/.exec(url.pathname);
  if (api) {
    const handler = (await import(`./api/${api[1]}.js`))[req.method];
    if (!handler) return send(405, "text/plain", "");
    const chunks = []; for await (const c of req) chunks.push(c);
    const r = await handler(new Request(url, { method: req.method, headers: req.headers, body: chunks.length ? Buffer.concat(chunks) : undefined }));
    return send(r.status, "application/json", await r.text());
  }
  const file = { "/": "index.html", "/page.js": "page.js", "/page.css": "page.css", "/lib/options.js": "lib/options.js" }[url.pathname];
  if (!file) return send(404, "text/plain", "Not found");
  send(200, types[file.split(".").pop()], await readFile(new URL(file, import.meta.url)));
}).listen(PORT, "127.0.0.1", () => console.log(`http://localhost:${PORT}  test code: ana-${sign("ana")}`));
