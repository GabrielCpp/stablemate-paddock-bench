// Opens fresh records through the backend's gRPC services and prints them as JSON on stdout.
// Run from the repository root: node docs/services/it-portal/ops/open-ticket.mjs [ticket|asset|article]
//   ticket:  a ticket opened by the customer casey@example.com, prints {"id","title","stamp"}
//   asset:   a device added by the agent alex@example.com and linked to a fresh ticket,
//            prints {"id","tag","ticket"}
//   article: a draft article written by alex@example.com and linked to a fresh ticket,
//            prints {"id","title","ticket"}
import { createRequire } from "node:module";
import path from "node:path";

const kind = process.argv[2] ?? "ticket";
const gamma = path.resolve("../gamma");
const idp = "http://127.0.0.1:29000";
const clientId = "ticket-desk-web";
const clientSecret = "local-web-secret";
const redirectUri = "http://localhost:5374/auth/callback";

const fail = (message) => {
  console.error(message);
  process.exit(1);
};

const local = (raw, base = idp) => {
  const url = new URL(raw, base);
  return new URL(`${url.pathname}${url.search}`, idp).href;
};

const unescape = (text) => text.replace(/&amp;/g, "&").replace(/&quot;/g, '"');

async function signIn(email) {
  const jar = new Map();
  const keep = (res) => {
    for (const line of res.headers.getSetCookie?.() ?? []) {
      const [pair] = line.split(";");
      const at = pair.indexOf("=");
      jar.set(pair.slice(0, at).trim(), pair.slice(at + 1).trim());
    }
  };
  const cookie = () => [...jar].map(([k, v]) => `${k}=${v}`).join("; ");
  const step = async (url, init = {}) => {
    const res = await fetch(url, { ...init, redirect: "manual", headers: { ...(init.headers ?? {}), cookie: cookie() } });
    keep(res);
    return res;
  };
  const follow = async (url, init) => {
    let res = await step(url, init);
    let at = url;
    for (let hop = 0; hop < 8 && res.status >= 300 && res.status < 400; hop += 1) {
      const location = res.headers.get("location") ?? "";
      if (location.startsWith(redirectUri)) {
        return { code: new URL(location).searchParams.get("code") };
      }
      at = local(location, at);
      res = await step(at);
    }
    return { res, at, html: await res.text() };
  };
  const choose = (html, at) => {
    const link = [...html.matchAll(/<a\b[^>]*href="([^"]+)"[^>]*>[\s\S]*?<\/a>/g)].find((m) => m[0].includes(email));
    if (link) {
      return { url: local(unescape(link[1]), at), init: {} };
    }
    const form = [...html.matchAll(/<form\b[\s\S]*?<\/form>/g)].map((m) => m[0]).find((f) => f.includes(email));
    if (!form) {
      return undefined;
    }
    const action = unescape((form.match(/action="([^"]*)"/) ?? [])[1] ?? at);
    const method = ((form.match(/method="([^"]*)"/) ?? [])[1] ?? "POST").toUpperCase();
    const body = new URLSearchParams();
    for (const field of form.matchAll(/<input\b[^>]*>/g)) {
      const name = (field[0].match(/name="([^"]+)"/) ?? [])[1];
      const value = (field[0].match(/value="([^"]*)"/) ?? [])[1] ?? "";
      const type = (field[0].match(/type="([^"]+)"/) ?? [])[1] ?? "text";
      if (!name || type === "submit") continue;
      if (type === "radio" && !field[0].includes(email)) continue;
      body.append(name, unescape(value) || (/email|user|login/i.test(name) ? email : value));
    }
    const buttons = [...form.matchAll(/<button\b[^>]*>[\s\S]*?<\/button>/g)].map((m) => m[0]);
    const button = buttons.find((b) => b.includes(email)) ?? buttons[0];
    const buttonName = button && (button.match(/name="([^"]+)"/) ?? [])[1];
    if (buttonName) {
      body.append(buttonName, unescape((button.match(/value="([^"]*)"/) ?? [])[1] ?? ""));
    }
    const target = local(action, at);
    return method === "GET"
      ? { url: `${target}${target.includes("?") ? "&" : "?"}${body}`, init: {} }
      : { url: target, init: { method: "POST", body, headers: { "content-type": "application/x-www-form-urlencoded" } } };
  };

  const meta = await (await fetch(`${idp}/.well-known/openid-configuration`)).json();
  const query = new URLSearchParams({
    response_type: "code",
    client_id: clientId,
    redirect_uri: redirectUri,
    scope: "openid profile email",
    state: "it-portal-book",
    nonce: "it-portal-book",
  });
  let outcome = await follow(`${local(meta.authorization_endpoint)}?${query}`);
  for (let round = 0; round < 3 && !outcome.code; round += 1) {
    const next = choose(outcome.html, outcome.at);
    if (!next) {
      fail(`no sign-in control for ${email} at ${outcome.at} (${outcome.res.status}): ${outcome.html.slice(0, 1500)}`);
    }
    outcome = await follow(next.url, next.init);
  }
  if (!outcome.code) {
    fail(`sign-in for ${email} never returned a code`);
  }
  const grant = await fetch(local(meta.token_endpoint), {
    method: "POST",
    body: new URLSearchParams({
      grant_type: "authorization_code",
      code: outcome.code,
      redirect_uri: redirectUri,
      client_id: clientId,
      client_secret: clientSecret,
    }),
  });
  const tokens = await grant.json().catch(() => ({}));
  if (!tokens.access_token) {
    fail(`token exchange for ${email} refused: ${grant.status} ${JSON.stringify(tokens)}`);
  }
  return tokens.access_token;
}

const require = createRequire(path.join(gamma, "package.json"));
const { createServer } = await import(require.resolve("vite"));
const server = await createServer({
  root: gamma,
  configFile: false,
  logLevel: "silent",
  appType: "custom",
  server: { middlewareMode: true, hmr: false },
});
try {
  const { createClient } = await server.ssrLoadModule("@connectrpc/connect");
  const { createGrpcTransport } = await server.ssrLoadModule("@connectrpc/connect-node");
  const { TicketService } = await server.ssrLoadModule("@gamma/protobuf/ticket");
  const as = (token, port) => createGrpcTransport({
    baseUrl: `http://127.0.0.1:${port}`,
    interceptors: [(next) => (req) => {
      req.header.set("authorization", `Bearer ${token}`);
      return next(req);
    }],
  });
  const stamp = Date.now();
  const customer = await signIn("casey@example.com");
  const openTicket = async () => {
    const title = `QA ticket ${stamp}`;
    const made = await createClient(TicketService, as(customer, 52051)).createTicket({
      title,
      description: "Opened by the it-portal book.",
      category: 1,
      priority: 2,
    });
    return { id: made.id, title, stamp: String(stamp) };
  };

  if (kind === "asset") {
    const agent = await signIn("alex@example.com");
    const { AssetService } = await server.ssrLoadModule("@gamma/protobuf/asset");
    const tag = `QA-${stamp}`;
    const made = await createClient(AssetService, as(agent, 52054)).createAsset({ tag, model: "ThinkPad T14", kind: 1 });
    const ticket = await openTicket();
    await createClient(TicketService, as(agent, 52051)).linkAsset({ ticketId: ticket.id, assetId: made.id });
    console.log(JSON.stringify({ id: made.id, tag, ticket: ticket.id }));
  } else if (kind === "article") {
    const agent = await signIn("alex@example.com");
    const { KnowledgeService } = await server.ssrLoadModule("@gamma/protobuf/knowledge");
    const title = `QA article ${stamp}`;
    const made = await createClient(KnowledgeService, as(agent, 52056)).createArticle({
      title,
      body: "Restart the client.",
      category: "network",
      tags: ["vpn"],
    });
    const ticket = await openTicket();
    await createClient(TicketService, as(agent, 52051)).linkArticle({ ticketId: ticket.id, articleId: made.id });
    console.log(JSON.stringify({ id: made.id, title, ticket: ticket.id }));
  } else {
    console.log(JSON.stringify(await openTicket()));
  }
} finally {
  await server.close();
}
