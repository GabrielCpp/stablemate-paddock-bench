import { UserRole } from "@gamma/protobuf/user";
import { redirect, type Handle, type RequestEvent } from "@sveltejs/kit";
import { createClients, type Clients } from "./clients";
import { loadAuthConfig, type AuthConfig, type Env } from "./config";
import { sign, unsign } from "./cookies";
import { createOidcProvider, type OidcProvider } from "./oidc";
import { SessionManager, safeReturnTo, type Role, type SessionUser } from "./session";
import { MemoryStore, type SessionStore } from "./store";

export interface AppLocals {
  session: { user: SessionUser };
  clients: Clients;
}

export interface HandleOptions {
  app: string;
  defaultPublicUrl: string;
  env: () => Env;
  store?: SessionStore;
  provider?: (config: AuthConfig) => OidcProvider;
  makeClients?: (token: string) => Clients;
  authorize?: (user: SessionUser, event: RequestEvent) => Response | undefined;
}

const roles: Partial<Record<UserRole, Role>> = {
  [UserRole.CUSTOMER]: "customer",
  [UserRole.AGENT]: "agent",
  [UserRole.ADMIN]: "admin",
};

function html(status: number, body: string): Response {
  return new Response(`<!doctype html><meta charset="utf-8"><title>Ticket Desk</title>${body}`, {
    status,
    headers: { "content-type": "text/html; charset=utf-8" },
  });
}

export function requireRole(user: SessionUser, ...allowed: Role[]): Response | undefined {
  if (allowed.includes(user.role)) {
    return undefined;
  }
  return html(403, `<h1>Forbidden</h1><p>Your role (${user.role}) cannot open this page.</p><p><a href="/">Back</a></p>`);
}

export function createHandle(options: HandleOptions): Handle {
  const sessionCookie = `${options.app}_sid`;
  const loginCookie = `${options.app}_login`;
  const store = options.store ?? new MemoryStore();
  let state: { config: AuthConfig; manager: SessionManager; secure: boolean } | undefined;

  const init = () => {
    if (state) {
      return state;
    }
    const env = options.env();
    const config = loadAuthConfig(env, options.defaultPublicUrl);
    const makeClients = options.makeClients ?? ((token: string) => createClients(token, { env }));
    const manager = new SessionManager({
      provider: (options.provider ?? createOidcProvider)(config),
      store,
      redirectUri: `${config.publicUrl}/auth/callback`,
      loadUser: async (accessToken) => {
        const me = await makeClients(accessToken).user.getMe({});
        return {
          sub: me.sub,
          email: me.email,
          name: me.name,
          role: roles[me.role] ?? "customer",
          teamId: me.teamId,
          isTeamLead: me.isTeamLead,
        };
      },
    });
    state = { config, manager, secure: config.publicUrl.startsWith("https:") };
    return state;
  };

  const cookieOptions = (secure: boolean, maxAge: number) => ({
    path: "/",
    httpOnly: true,
    sameSite: "lax" as const,
    secure,
    maxAge,
  });

  return async ({ event, resolve }) => {
    const { pathname } = event.url;
    if (pathname === "/healthz") {
      return new Response("ok");
    }
    const { config, manager, secure } = init();

    if (pathname === "/auth/login") {
      const { url, state: loginState } = await manager.beginLogin(
        safeReturnTo(event.url.searchParams.get("returnTo")),
      );
      event.cookies.set(loginCookie, sign(loginState, config.sessionSecret), cookieOptions(secure, 600));
      redirect(302, url.toString());
    }

    if (pathname === "/auth/callback") {
      const expected = unsign(event.cookies.get(loginCookie), config.sessionSecret);
      event.cookies.delete(loginCookie, { path: "/" });
      if (!expected) {
        return html(400, `<h1>Sign-in expired</h1><p><a href="/auth/login">Try again</a></p>`);
      }
      const callback = new URL(`${event.url.pathname}${event.url.search}`, config.publicUrl);
      let signedIn: { sid: string; returnTo: string };
      try {
        signedIn = await manager.completeLogin(callback, expected);
      } catch {
        return html(400, `<h1>Sign-in failed</h1><p><a href="/auth/login">Try again</a></p>`);
      }
      event.cookies.set(sessionCookie, sign(signedIn.sid, config.sessionSecret), cookieOptions(secure, 24 * 60 * 60));
      redirect(302, signedIn.returnTo);
    }

    const sid = unsign(event.cookies.get(sessionCookie), config.sessionSecret);

    if (pathname === "/auth/logout" && event.request.method === "POST") {
      if (sid) {
        await manager.destroy(sid);
      }
      event.cookies.delete(sessionCookie, { path: "/" });
      redirect(303, "/auth/login");
    }

    const session = sid ? await manager.resolve(sid) : undefined;
    if (!session) {
      event.cookies.delete(sessionCookie, { path: "/" });
      if (event.request.headers.get("accept")?.includes("text/html")) {
        redirect(302, `/auth/login?returnTo=${encodeURIComponent(pathname + event.url.search)}`);
      }
      return new Response("sign in required", { status: 401 });
    }

    const denied = options.authorize?.(session.user, event);
    if (denied) {
      return denied;
    }
    const makeClients = options.makeClients ?? ((token: string) => createClients(token, { env: options.env() }));
    event.locals.session = { user: session.user };
    event.locals.clients = makeClients(session.accessToken);
    return resolve(event);
  };
}
