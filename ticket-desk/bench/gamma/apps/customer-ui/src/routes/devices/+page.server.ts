import { call } from "@gamma/common/server";
import type { PageServerLoad } from "./$types";

export const load = (async ({ locals }) => {
  const reply = await call(locals.clients.asset.listMyAssets({}));
  return { assets: reply.assets };
}) satisfies PageServerLoad;
