import { Code, ConnectError } from "@connectrpc/connect";
import type { Clients } from "./server/clients";
import type { SessionUser } from "./server/session";

type Handlers = {
  [S in keyof Clients]?: {
    [M in keyof Clients[S]]?: Clients[S][M] extends (request: infer Q, ...rest: never[]) => unknown
      ? (request: Q) => unknown
      : never;
  };
};

export function stubClients(handlers: Handlers): Clients {
  const services = handlers as Record<string, Record<string, ((request: unknown) => unknown) | undefined>>;
  return new Proxy({} as Clients, {
    get: (_target, service: string) =>
      new Proxy(
        {},
        {
          get: (_inner, method: string) => async (request: unknown) => {
            const handler = services[service]?.[method];
            if (!handler) {
              throw new ConnectError(`unexpected ${service}.${method}`, Code.Unimplemented);
            }
            return handler(request);
          },
        },
      ),
  });
}

export const casey: SessionUser = {
  sub: "u-casey",
  email: "casey@example.com",
  name: "Casey",
  role: "customer",
  teamId: "",
  isTeamLead: false,
};

export const alex: SessionUser = {
  sub: "u-alex",
  email: "alex@example.com",
  name: "Alex",
  role: "agent",
  teamId: "team-1",
  isTeamLead: false,
};

export interface FakeEventInit {
  clients: Clients;
  user?: SessionUser;
  params?: Record<string, string>;
  url?: string;
  form?: Record<string, string | string[]>;
}

export function fakeEvent<E>(init: FakeEventInit): E {
  const body = new FormData();
  for (const [key, value] of Object.entries(init.form ?? {})) {
    for (const item of Array.isArray(value) ? value : [value]) {
      body.append(key, item);
    }
  }
  return {
    locals: { clients: init.clients, session: { user: init.user ?? casey } },
    params: init.params ?? {},
    url: new URL(init.url ?? "http://localhost/"),
    depends: () => undefined,
    request: new Request(init.url ?? "http://localhost/", { method: "POST", body }),
  } as E;
}
