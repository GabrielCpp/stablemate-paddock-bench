import { call } from "@gamma/common/server";
import type { PageServerLoad } from "./$types";

const objectKinds = ["ticket", "user", "asset", "notification", "report", "attachment"];

export const load = (async ({ locals, url }) => {
  const objectKind = url.searchParams.get("objectKind") ?? "ticket";
  const objectId = (url.searchParams.get("objectId") ?? "").trim();
  const actor = (url.searchParams.get("actor") ?? "").trim();
  const action = (url.searchParams.get("action") ?? "").trim();
  const events = objectId
    ? (
        await call(
          locals.clients.audit.listAuditEvents({ objectKind, objectId, actor, action, pageSize: 200 }),
        )
      ).events
    : [];
  return { events, objectKind, objectId, actor, action, objectKinds };
}) satisfies PageServerLoad;
