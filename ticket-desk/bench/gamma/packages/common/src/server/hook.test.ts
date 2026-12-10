import type { RequestEvent } from "@sveltejs/kit";
import { describe, expect, it, vi } from "vitest";
import type { Clients } from "./clients";
import { createHandle, requireRole } from "./hook";
import type { OidcProvider } from "./oidc";

function fakeClients(): Clients {
  const me = { sub: "u-1", email: "alex@example.com", name: "Alex", role: 2, teamId: "workplace", isTeamLead: false };
  return { user: { getMe: vi.fn(async () => me) } } as unknown as Clients;
}

const provider: OidcProvider = {
  authorizationUrl: async (redirectUri, checks) =>
    new URL(`http://issuer.example.com/authorize?state=${checks.state}&redirect_uri=${encodeURIComponent(redirectUri)}`),
  exchange: async () => ({ accessToken: "access", refreshToken: "refresh", expiresIn: 900 }),
  refresh: async () => ({ accessToken: "access-2", refreshToken: "refresh-2", expiresIn: 900 }),
};

function build(authorize?: Parameters<typeof createHandle>[0]["authorize"]) {
  const jar = new Map<string, string>();
  const handle = createHandle({
    app: "test-app",
    defaultPublicUrl: "http://localhost:5173",
    env: () => ({ SESSION_SECRET: "secret" }),
    provider: () => provider,
    makeClients: () => fakeClients(),
    authorize,
  });
  const cookies = {
    get: (name: string) => jar.get(name),
    set: (name: string, value: string) => void jar.set(name, value),
    delete: (name: string) => void jar.delete(name),
  };
  const call = async (path: string, init: { method?: string; accept?: string } = {}) => {
    const event = {
      url: new URL(path, "http://localhost:5173"),
      request: new Request(new URL(path, "http://localhost:5173"), {
        method: init.method ?? "GET",
        headers: { accept: init.accept ?? "text/html" },
      }),
      cookies,
      locals: {} as Record<string, unknown>,
    } as unknown as RequestEvent;
    const resolve = vi.fn(async () => new Response("page"));
    try {
      const response = await handle({ event, resolve });
      return { response, event, resolve, redirect: undefined as string | undefined };
    } catch (thrown) {
      const redirect = thrown as { status: number; location: string };
      return { response: undefined, event, resolve, redirect: redirect.location };
    }
  };
  return { call, jar };
}

async function signedIn(call: ReturnType<typeof build>["call"]) {
  const login = await call("/auth/login?returnTo=/tickets");
  const state = new URL(login.redirect ?? "").searchParams.get("state");
  const callback = await call(`/auth/callback?code=c&state=${state}`);
  return callback.redirect;
}

describe("handle hook", () => {
  it("answers the health probe without a session", async () => {
    const { call } = build();
    const { response } = await call("/healthz");
    expect(await response?.text()).toBe("ok");
  });

  it("sends a browser without a session to sign in and remembers the page", async () => {
    const { call } = build();
    const { redirect } = await call("/tickets?page=2");
    expect(redirect).toBe("/auth/login?returnTo=%2Ftickets%3Fpage%3D2");
  });

  it("answers 401 to a data request without a session", async () => {
    const { call } = build();
    const { response } = await call("/tickets/__data.json", { accept: "application/json" });
    expect(response?.status).toBe(401);
  });

  it("signs in, then puts the session and clients on locals", async () => {
    const { call, jar } = build();
    expect(await signedIn(call)).toBe("/tickets");
    expect(jar.has("test-app_sid")).toBe(true);
    const { event, resolve } = await call("/tickets");
    expect(resolve).toHaveBeenCalled();
    expect((event.locals as { session: { user: { role: string } } }).session.user.role).toBe("agent");
    expect((event.locals as { clients: unknown }).clients).toBeDefined();
  });

  it("rejects a callback that does not match the login it started", async () => {
    const { call } = build();
    await call("/auth/login");
    const { response } = await call("/auth/callback?code=c&state=forged");
    expect(response?.status).toBe(400);
  });

  it("signs out and forgets the session", async () => {
    const { call, jar } = build();
    await signedIn(call);
    const { redirect } = await call("/auth/logout", { method: "POST" });
    expect(redirect).toBe("/auth/login");
    expect(jar.has("test-app_sid")).toBe(false);
  });

  it("lets the app refuse a role", async () => {
    const { call } = build((user) => requireRole(user, "admin"));
    await signedIn(call);
    const { response, resolve } = await call("/admin");
    expect(response?.status).toBe(403);
    expect(resolve).not.toHaveBeenCalled();
  });
});
