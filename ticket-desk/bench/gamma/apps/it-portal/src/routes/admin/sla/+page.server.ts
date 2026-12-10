import { call, failed } from "@gamma/common/server";
import { articleCategories } from "@gamma/common";
import { fail } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

const priorityKeys = ["low", "normal", "high", "critical"] as const;

export const load = (async ({ locals }) => {
  const reply = await call(locals.clients.sla.listPolicies({}));
  return { policies: reply.policies, categories: articleCategories, priorities: [...priorityKeys] };
}) satisfies PageServerLoad;

export const actions: Actions = {
  save: async ({ locals, request }) => {
    const data = await request.formData();
    const firstResponseMinutes = Number(data.get("firstResponseMinutes"));
    const resolutionMinutes = Number(data.get("resolutionMinutes"));
    if (!Number.isInteger(firstResponseMinutes) || !Number.isInteger(resolutionMinutes)) {
      return fail(400, { error: "Give both targets in whole minutes." });
    }
    try {
      await locals.clients.sla.upsertPolicy({
        policy: {
          category: String(data.get("category") ?? ""),
          priority: String(data.get("priority") ?? ""),
          firstResponseMinutes,
          resolutionMinutes,
          notifyTeamLead: data.has("notifyTeamLead"),
          raisePriority: data.has("raisePriority"),
        },
      });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Policy saved." };
  },
  remove: async ({ locals, request }) => {
    const data = await request.formData();
    try {
      await locals.clients.sla.deletePolicy({
        category: String(data.get("category") ?? ""),
        priority: String(data.get("priority") ?? ""),
      });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Policy removed." };
  },
};
