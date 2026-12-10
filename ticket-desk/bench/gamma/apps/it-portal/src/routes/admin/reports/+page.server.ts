import { call, failed } from "@gamma/common/server";
import { fail } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals }) => {
  const reply = await call(locals.clients.reporting.listScheduledReports({}));
  return { reports: reply.reports, kinds: ["queue", "workload", "sla"] };
}) satisfies PageServerLoad;

function recipients(raw: FormDataEntryValue | null): string[] {
  return String(raw ?? "")
    .split(/[,\s]+/)
    .filter(Boolean);
}

export const actions: Actions = {
  create: async ({ locals, request }) => {
    const data = await request.formData();
    const cron = String(data.get("cron") ?? "").trim();
    if (!cron) {
      return fail(400, { error: "Give a schedule as five cron fields." });
    }
    try {
      await locals.clients.reporting.createScheduledReport({
        kind: String(data.get("kind") ?? ""),
        cron,
        recipients: recipients(data.get("recipients")),
      });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Schedule created." };
  },
  remove: async ({ locals, request }) => {
    const data = await request.formData();
    try {
      await locals.clients.reporting.deleteScheduledReport({ id: String(data.get("id") ?? "") });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Schedule removed." };
  },
  run: async ({ locals, request }) => {
    const data = await request.formData();
    try {
      await locals.clients.reporting.runReport({
        kind: String(data.get("kind") ?? ""),
        recipients: recipients(data.get("recipients")),
      });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Report sent." };
  },
};
