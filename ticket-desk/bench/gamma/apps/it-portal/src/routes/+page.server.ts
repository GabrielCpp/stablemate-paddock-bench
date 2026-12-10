import { call, failed, optional, resolveNames } from "@gamma/common/server";
import { parseQueueFilter } from "$lib/queue";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, url, depends }) => {
  depends("app:queue");
  const { ticket, sla } = locals.clients;
  const filter = parseQueueFilter(url.searchParams);
  const assigneeId = filter.assignee === "me" ? locals.session.user.sub : filter.assignee === "none" ? "" : filter.assignee;
  const reply = filter.query
    ? await call(ticket.searchTickets({ query: filter.query, pageSize: 100 }))
    : await call(
        ticket.listTickets({
          statuses: filter.statuses,
          category: filter.category,
          priority: filter.priority,
          assigneeId,
          teamId: filter.team,
          sort: filter.sort,
          descending: filter.descending,
          pageSize: 100,
        }),
      );
  const tickets = reply.tickets.filter(
    (item) => filter.assignee !== "none" || item.assigneeId === "",
  );
  const [atRisk, summary, names] = await Promise.all([
    optional(sla.listAtRisk({ withinMinutes: 120, teamId: "" }).then((r) => r.tickets), []),
    optional(ticket.getQueueSummary({}), undefined),
    resolveNames(locals.clients, tickets.map((item) => item.assigneeId)),
  ]);
  return {
    tickets,
    total: reply.total,
    atRisk,
    summary,
    names,
    filter,
  };
}) satisfies PageServerLoad;

export const actions: Actions = {
  assignSelf: async ({ locals, request }) => {
    const data = await request.formData();
    try {
      await locals.clients.ticket.assignTicket({
        ticketId: String(data.get("ticketId") ?? ""),
        assigneeId: locals.session.user.sub,
        teamId: locals.session.user.teamId,
      });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Assigned to you." };
  },
};
