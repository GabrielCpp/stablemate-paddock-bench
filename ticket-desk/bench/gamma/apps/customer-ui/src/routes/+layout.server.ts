import { optional } from "@gamma/common/server";
import type { LayoutServerLoad } from "./$types";

export const load = (async ({ locals, depends }) => {
  depends("app:notifications");
  const unread = await optional(
    locals.clients.notifications.listUnread({ pageSize: 1 }).then((reply) => reply.unreadCount),
    0,
  );
  return { user: locals.session.user, unread };
}) satisfies LayoutServerLoad;
