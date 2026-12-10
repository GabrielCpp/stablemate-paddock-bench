export type Env = Record<string, string | undefined>;

export const serviceNames = [
  "ticket",
  "user",
  "notifications",
  "asset",
  "sla",
  "knowledge",
  "attachment",
  "audit",
  "reporting",
] as const;

export type ServiceName = (typeof serviceNames)[number];

const defaultPorts: Record<ServiceName, number> = {
  ticket: 50051,
  user: 50052,
  notifications: 50053,
  asset: 50054,
  sla: 50055,
  knowledge: 50056,
  attachment: 50057,
  audit: 50058,
  reporting: 50059,
};

export function serviceBaseUrl(service: ServiceName, env: Env): string {
  const addr = env[`GRPC_${service.toUpperCase()}_ADDR`] || `localhost:${defaultPorts[service]}`;
  return addr.includes("://") ? addr : `http://${addr}`;
}

export interface AuthConfig {
  issuer: string;
  internalUrl?: string;
  browserUrl?: string;
  clientId: string;
  clientSecret?: string;
  sessionSecret: string;
  publicUrl: string;
}

export function loadAuthConfig(env: Env, defaultPublicUrl: string): AuthConfig {
  const sessionSecret = env.SESSION_SECRET;
  if (!sessionSecret) {
    throw new Error("SESSION_SECRET is required");
  }
  return {
    issuer: env.OIDC_ISSUER || "http://localhost:9000",
    internalUrl: env.OIDC_INTERNAL_URL || undefined,
    browserUrl: env.OIDC_PUBLIC_URL || undefined,
    clientId: env.OIDC_CLIENT_ID || "ticket-desk-web",
    clientSecret: env.OIDC_CLIENT_SECRET || undefined,
    sessionSecret,
    publicUrl: (env.PUBLIC_APP_URL || defaultPublicUrl).replace(/\/$/, ""),
  };
}
