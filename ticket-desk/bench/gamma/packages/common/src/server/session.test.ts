import { describe, expect, it, vi } from "vitest";
import type { LoginChecks, OidcProvider, TokenSet } from "./oidc";
import { SessionManager, safeReturnTo, type SessionUser } from "./session";
import { MemoryStore } from "./store";

const user: SessionUser = {
  sub: "u-1",
  email: "casey@example.com",
  name: "Casey",
  role: "customer",
  teamId: "",
  isTeamLead: false,
};

function setup() {
  let now = 1_000_000;
  let counter = 0;
  const exchanged: LoginChecks[] = [];
  const provider: OidcProvider = {
    authorizationUrl: vi.fn(async (redirectUri, checks) => {
      const url = new URL("http://issuer.example.com/authorize");
      url.searchParams.set("redirect_uri", redirectUri);
      url.searchParams.set("state", checks.state);
      return url;
    }),
    exchange: vi.fn(async (_url, checks): Promise<TokenSet> => {
      exchanged.push(checks);
      return { accessToken: "access-0", refreshToken: "refresh-0", expiresIn: 900 };
    }),
    refresh: vi.fn(async (): Promise<TokenSet> => {
      counter += 1;
      return { accessToken: `access-${counter}`, refreshToken: `refresh-${counter}`, expiresIn: 900 };
    }),
  };
  const loadUser = vi.fn(async () => user);
  const store = new MemoryStore(() => now);
  const manager = new SessionManager({
    provider,
    store,
    redirectUri: "http://localhost:5173/auth/callback",
    loadUser,
    now: () => now,
  });
  return { manager, provider, loadUser, exchanged, advance: (ms: number) => (now += ms) };
}

async function signIn(manager: SessionManager) {
  const { url, state } = await manager.beginLogin("/tickets/TD-1");
  const callback = new URL(`http://localhost:5173/auth/callback?code=c&state=${state}`);
  return { url, state, ...(await manager.completeLogin(callback, state)) };
}

describe("SessionManager login", () => {
  it("starts the code flow with the registered redirect uri", async () => {
    const { manager } = setup();
    const { url } = await manager.beginLogin("/");
    expect(url.searchParams.get("redirect_uri")).toBe("http://localhost:5173/auth/callback");
  });

  it("completes the flow with the stored checks and returns where to go", async () => {
    const { manager, exchanged } = setup();
    const result = await signIn(manager);
    expect(result.returnTo).toBe("/tickets/TD-1");
    expect(exchanged[0]?.state).toBe(result.state);
    expect(exchanged[0]?.codeVerifier).toBeTruthy();
    const session = await manager.resolve(result.sid);
    expect(session?.accessToken).toBe("access-0");
    expect(session?.user.email).toBe("casey@example.com");
  });

  it("rejects a callback whose state differs", async () => {
    const { manager } = setup();
    const { state } = await manager.beginLogin("/");
    const callback = new URL("http://localhost:5173/auth/callback?code=c&state=other");
    await expect(manager.completeLogin(callback, state)).rejects.toThrow("state mismatch");
  });

  it("accepts a login state only once", async () => {
    const { manager } = setup();
    const { state } = await manager.beginLogin("/");
    const callback = new URL(`http://localhost:5173/auth/callback?code=c&state=${state}`);
    await manager.completeLogin(callback, state);
    await expect(manager.completeLogin(callback, state)).rejects.toThrow("login expired");
  });

  it("only returns to paths on this site", () => {
    expect(safeReturnTo("/tickets")).toBe("/tickets");
    expect(safeReturnTo("//evil.example.com")).toBe("/");
    expect(safeReturnTo("https://evil.example.com")).toBe("/");
    expect(safeReturnTo(null)).toBe("/");
  });
});

describe("SessionManager refresh", () => {
  it("keeps the tokens while they are fresh", async () => {
    const { manager, provider, advance } = setup();
    const { sid } = await signIn(manager);
    advance(10 * 60 * 1000);
    expect((await manager.resolve(sid))?.accessToken).toBe("access-0");
    expect(provider.refresh).not.toHaveBeenCalled();
  });

  it("refreshes close to expiry and stores the new tokens", async () => {
    const { manager, provider, loadUser, advance } = setup();
    const { sid } = await signIn(manager);
    advance(14 * 60 * 1000 + 45_000);
    const session = await manager.resolve(sid);
    expect(session?.accessToken).toBe("access-1");
    expect(session?.refreshToken).toBe("refresh-1");
    expect(provider.refresh).toHaveBeenCalledWith("refresh-0");
    expect(loadUser).toHaveBeenLastCalledWith("access-1");
    expect((await manager.resolve(sid))?.accessToken).toBe("access-1");
  });

  it("shares one refresh between concurrent requests", async () => {
    const { manager, provider, advance } = setup();
    const { sid } = await signIn(manager);
    advance(20 * 60 * 1000);
    const [a, b] = await Promise.all([manager.resolve(sid), manager.resolve(sid)]);
    expect(provider.refresh).toHaveBeenCalledTimes(1);
    expect(a?.accessToken).toBe(b?.accessToken);
  });

  it("ends the session when the refresh is refused", async () => {
    const { manager, provider, advance } = setup();
    const { sid } = await signIn(manager);
    vi.mocked(provider.refresh).mockRejectedValueOnce(new Error("invalid_grant"));
    advance(20 * 60 * 1000);
    expect(await manager.resolve(sid)).toBeUndefined();
    expect(await manager.resolve(sid)).toBeUndefined();
  });

  it("forgets a destroyed session", async () => {
    const { manager } = setup();
    const { sid } = await signIn(manager);
    await manager.destroy(sid);
    expect(await manager.resolve(sid)).toBeUndefined();
  });
});
