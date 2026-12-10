import { newId } from "./cookies";
import { newChecks, type LoginChecks, type OidcProvider, type TokenSet } from "./oidc";
import type { SessionStore } from "./store";

export type Role = "customer" | "agent" | "admin";

export interface SessionUser {
  sub: string;
  email: string;
  name: string;
  role: Role;
  teamId: string;
  isTeamLead: boolean;
}

export interface Session {
  accessToken: string;
  refreshToken?: string;
  expiresAt: number;
  user: SessionUser;
}

interface PendingLogin extends LoginChecks {
  returnTo: string;
}

export interface SessionManagerOptions {
  provider: OidcProvider;
  store: SessionStore;
  redirectUri: string;
  loadUser: (accessToken: string) => Promise<SessionUser>;
  now?: () => number;
  refreshMarginSeconds?: number;
  sessionTtlSeconds?: number;
}

const pendingTtlSeconds = 600;

export function safeReturnTo(value: string | null | undefined): string {
  if (!value || !value.startsWith("/") || value.startsWith("//") || value.startsWith("/\\")) {
    return "/";
  }
  return value;
}

export class SessionManager {
  private readonly now: () => number;
  private readonly margin: number;
  private readonly ttl: number;
  private readonly refreshing = new Map<string, Promise<Session | undefined>>();

  constructor(private readonly options: SessionManagerOptions) {
    this.now = options.now ?? Date.now;
    this.margin = options.refreshMarginSeconds ?? 30;
    this.ttl = options.sessionTtlSeconds ?? 24 * 60 * 60;
  }

  async beginLogin(returnTo: string): Promise<{ url: URL; state: string }> {
    const checks = newChecks();
    const pending: PendingLogin = { ...checks, returnTo: safeReturnTo(returnTo) };
    await this.options.store.set(`login:${checks.state}`, pending, pendingTtlSeconds);
    const url = await this.options.provider.authorizationUrl(this.options.redirectUri, checks);
    return { url, state: checks.state };
  }

  async completeLogin(callbackUrl: URL, expectedState: string): Promise<{ sid: string; returnTo: string }> {
    if (callbackUrl.searchParams.get("state") !== expectedState) {
      throw new Error("state mismatch");
    }
    const key = `login:${expectedState}`;
    const pending = await this.options.store.get<PendingLogin>(key);
    if (!pending) {
      throw new Error("login expired");
    }
    await this.options.store.delete(key);
    const tokens = await this.options.provider.exchange(callbackUrl, pending);
    const session = await this.fromTokens(tokens);
    const sid = newId();
    await this.options.store.set(`session:${sid}`, session, this.ttl);
    return { sid, returnTo: pending.returnTo };
  }

  async resolve(sid: string): Promise<Session | undefined> {
    const session = await this.options.store.get<Session>(`session:${sid}`);
    if (!session) {
      return undefined;
    }
    if (session.expiresAt - this.margin * 1000 > this.now()) {
      return session;
    }
    const inflight = this.refreshing.get(sid);
    if (inflight) {
      return inflight;
    }
    const attempt = this.refresh(sid, session).finally(() => this.refreshing.delete(sid));
    this.refreshing.set(sid, attempt);
    return attempt;
  }

  async destroy(sid: string): Promise<void> {
    await this.options.store.delete(`session:${sid}`);
  }

  private async refresh(sid: string, session: Session): Promise<Session | undefined> {
    if (!session.refreshToken) {
      await this.destroy(sid);
      return undefined;
    }
    try {
      const tokens = await this.options.provider.refresh(session.refreshToken);
      const next = await this.fromTokens(tokens, session.refreshToken);
      await this.options.store.set(`session:${sid}`, next, this.ttl);
      return next;
    } catch {
      await this.destroy(sid);
      return undefined;
    }
  }

  private async fromTokens(tokens: TokenSet, previousRefreshToken?: string): Promise<Session> {
    return {
      accessToken: tokens.accessToken,
      refreshToken: tokens.refreshToken ?? previousRefreshToken,
      expiresAt: this.now() + tokens.expiresIn * 1000,
      user: await this.options.loadUser(tokens.accessToken),
    };
  }
}
