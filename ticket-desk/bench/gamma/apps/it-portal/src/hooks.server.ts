import { env } from "$env/dynamic/private";
import { env as publicEnv } from "$env/dynamic/public";
import { createHandle, requireRole } from "@gamma/common/server";

export const handle = createHandle({
  app: "it-portal",
  defaultPublicUrl: "http://localhost:5174",
  env: () => ({ ...publicEnv, ...env }),
  authorize: (user, event) =>
    event.url.pathname.startsWith("/admin")
      ? requireRole(user, "admin")
      : requireRole(user, "agent", "admin"),
});
