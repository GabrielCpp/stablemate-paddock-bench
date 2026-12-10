import { env } from "$env/dynamic/private";
import { env as publicEnv } from "$env/dynamic/public";
import { createHandle } from "@gamma/common/server";

export const handle = createHandle({
  app: "customer-ui",
  defaultPublicUrl: "http://localhost:5173",
  env: () => ({ ...publicEnv, ...env }),
});
