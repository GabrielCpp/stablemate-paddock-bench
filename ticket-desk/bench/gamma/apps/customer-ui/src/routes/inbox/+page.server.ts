import { call, failed } from "@gamma/common/server";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, depends }) => {
  depends("app:notifications");
  const reply = await call(locals.clients.notifications.listNotifications({ pageSize: 100 }));
  return { notifications: reply.notifications };
}) satisfies PageServerLoad;

export const actions: Actions = {
  read: async ({ locals, request }) => {
    const data = await request.formData();
    try {
      await locals.clients.notifications.markRead({ ids: [String(data.get("id") ?? "")] });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Marked as read." };
  },
  readAll: async ({ locals }) => {
    try {
      await locals.clients.notifications.markAllRead({});
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Everything is marked as read." };
  },
};
