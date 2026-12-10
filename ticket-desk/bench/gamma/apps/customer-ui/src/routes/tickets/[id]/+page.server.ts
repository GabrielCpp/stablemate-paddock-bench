import { call, failed, optional, resolveNames, ticketAttachments } from "@gamma/common/server";
import { error, fail } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, params, depends }) => {
  depends("app:ticket");
  const { ticket, sla } = locals.clients;
  const detail = await call(ticket.getTicket({ ticketId: params.id }));
  const record = detail.ticket;
  if (!record) {
    error(404, "Ticket not found");
  }
  const [comments, timers] = await Promise.all([
    call(ticket.listComments({ ticketId: params.id, pageSize: 200 })),
    optional(sla.getTicketSla({ ticketId: params.id }), undefined),
  ]);
  const attachmentIds = [
    ...record.attachmentIds,
    ...comments.comments.flatMap((item) => item.attachmentIds),
  ];
  const [files, names] = await Promise.all([
    ticketAttachments(locals.clients, [...new Set(attachmentIds)]),
    resolveNames(locals.clients, [
      ...comments.comments.map((item) => item.authorId),
      record.assigneeId,
    ]),
  ]);
  return {
    ticket: record,
    assignee: detail.assignee,
    comments: comments.comments,
    timers,
    names,
    ...files,
  };
}) satisfies PageServerLoad;

export const actions: Actions = {
  comment: async ({ locals, params, request }) => {
    const data = await request.formData();
    const body = String(data.get("body") ?? "").trim();
    if (!body) {
      return fail(400, { error: "Write a reply first." });
    }
    try {
      await locals.clients.ticket.addComment({
        ticketId: params.id,
        body,
        internal: false,
        attachmentIds: data.getAll("attachmentId").map(String),
      });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Reply sent." };
  },
  reopen: async ({ locals, params }) => {
    try {
      await locals.clients.ticket.reopenTicket({ ticketId: params.id });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Ticket reopened." };
  },
};
