import { createReadStream, existsSync, statSync } from "node:fs";
import { createServer, request } from "node:http";
import { extname, join, normalize } from "node:path";

const ROOT = new URL("./dist/", import.meta.url).pathname;
const API = new URL(process.env.API_URL ?? "http://api:8080");
const PORT = Number(process.env.PORT ?? 8080);
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml" };

const config = {
  authDomain: process.env.AUTH0_DOMAIN,
  authClientId: process.env.AUTH0_CLIENT_ID,
  authAudience: process.env.AUTH0_AUDIENCE,
  ldClientId: process.env.LD_CLIENT_ID,
  ldBaseUri: process.env.LD_BASE_URI,
};

function proxy(incoming, outgoing) {
  const upstream = request({ host: API.hostname, port: API.port, path: incoming.url, method: incoming.method, headers: incoming.headers },
    (answer) => { outgoing.writeHead(answer.statusCode, answer.headers); answer.pipe(outgoing); });
  upstream.on("error", () => { outgoing.writeHead(502); outgoing.end(); });
  incoming.pipe(upstream);
}

createServer((incoming, outgoing) => {
  const path = new URL(incoming.url, "http://page").pathname;
  if (path.startsWith("/api/")) return proxy(incoming, outgoing);
  if (path === "/config.js") {
    outgoing.writeHead(200, { "Content-Type": "text/javascript", "Cache-Control": "no-store" });
    return outgoing.end(`window.__config = ${JSON.stringify(config)};`);
  }
  let file = join(ROOT, normalize(path));
  if (!file.startsWith(ROOT) || !existsSync(file) || statSync(file).isDirectory()) file = join(ROOT, "index.html");
  outgoing.writeHead(200, { "Content-Type": TYPES[extname(file)] ?? "application/octet-stream" });
  createReadStream(file).pipe(outgoing);
}).listen(PORT);
