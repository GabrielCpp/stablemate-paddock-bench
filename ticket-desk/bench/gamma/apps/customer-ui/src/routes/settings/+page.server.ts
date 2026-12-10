import { call, failed } from "@gamma/common/server";
import { notificationKinds } from "@gamma/common";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals }) => {
  const preferences = await call(locals.clients.user.getPreferences({ sub: locals.session.user.sub }));
  const byKind = new Map(preferences.kinds.map((item) => [item.kind, item]));
  return {
    locale: preferences.locale,
    timeZone: preferences.timeZone,
    kinds: notificationKinds.map(({ kind, label }) => {
      const current = byKind.get(kind);
      return {
        kind,
        label,
        push: current?.push ?? true,
        sms: current?.sms ?? true,
        inApp: current?.inApp ?? true,
      };
    }),
  };
}) satisfies PageServerLoad;

export const actions: Actions = {
  save: async ({ locals, request }) => {
    const data = await request.formData();
    try {
      await locals.clients.user.setPreferences({
        preferences: {
          locale: String(data.get("locale") ?? ""),
          timeZone: String(data.get("timeZone") ?? ""),
          kinds: notificationKinds.map(({ kind }) => ({
            kind,
            push: data.has(`push:${kind}`),
            sms: data.has(`sms:${kind}`),
            inApp: data.has(`inApp:${kind}`),
          })),
        },
      });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Preferences saved." };
  },
};
