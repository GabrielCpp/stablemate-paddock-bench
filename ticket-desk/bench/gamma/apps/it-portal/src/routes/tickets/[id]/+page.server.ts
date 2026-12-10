import { call, failed, optional, resolveNames, ticketAttachments } from "@gamma/common/server";
import { parseEnum, ticketStatuses } from "@gamma/common";
import { ArticleStatus } from "@gamma/protobuf/knowledge";
import { TicketStatus } from "@gamma/protobuf/ticket";
import { error, fail } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, params, depends }) => {
  depends("app:ticket");
  const { ticket, sla, user, asset, knowledge } = locals.clients;
  const detail = await call(ticket.getTicket({ ticketId: params.id }));
  const record = detail.ticket;
  if (!record) {
    error(404, "Ticket not found");
  }
  const [comments, history, timers, agents, assets, library] = await Promise.all([
    call(ticket.listComments({ ticketId: params.id, pageSize: 200 })),
    call(ticket.listHistory({ ticketId: params.id, pageSize: 200 })),
    optional(sla.getTicketSla({ ticketId: params.id }), undefined),
    optional(user.listAgents({ teamId: "" }).then((r) => r.agents), []),
    optional(asset.listAssets({ pageSize: 100 }).then((r) => r.assets), []),
    optional(knowledge.listArticles({ status: ArticleStatus.PUBLISHED, pageSize: 100 }).then((r) => r.articles), []),
  ]);
  const linkedAssets = await Promise.all(
    record.assetIds.map((id) => optional(asset.getAsset({ assetId: id }), undefined)),
  );
  const linkedArticles = await Promise.all(
    record.articleIds.map((id) => optional(knowledge.getArticle({ articleId: id }), undefined)),
  );
  const attachmentIds = [...record.attachmentIds, ...comments.comments.flatMap((item) => item.attachmentIds)];
  const [files, names] = await Promise.all([
    ticketAttachments(locals.clients, [...new Set(attachmentIds)]),
    resolveNames(locals.clients, [
      ...comments.comments.map((item) => item.authorId),
      ...history.entries.map((item) => item.actorId),
      record.assigneeId,
    ]),
  ]);
  return {
    ticket: record,
    customer: detail.customer,
    assignee: detail.assignee,
    watchers: detail.watchers,
    comments: comments.comments,
    history: history.entries,
    timers,
    agents,
    assetChoices: assets.filter((item) => !record.assetIds.includes(item.id)),
    articleChoices: library.filter((item) => !record.articleIds.includes(item.id)),
    linkedAssets: linkedAssets.filter((item) => item !== undefined),
    linkedArticles: linkedArticles.filter((item) => item !== undefined),
    names,
    ...files,
  };
}) satisfies PageServerLoad;

async function run(work: () => Promise<unknown>, notice: string) {
  try {
    await work();
  } catch (cause) {
    return failed(cause);
  }
  return { notice };
}

export const actions: Actions = {
  assign: async ({ locals, params, request }) => {
    const data = await request.formData();
    const assigneeId = String(data.get("assigneeId") ?? "").trim();
    if (!assigneeId) {
      return fail(400, { error: "Choose who takes the ticket." });
    }
    const agent = await locals.clients.user.getUser({ sub: assigneeId }).catch(() => undefined);
    return run(
      () =>
        locals.clients.ticket.assignTicket({
          ticketId: params.id,
          assigneeId,
          teamId: agent?.teamId ?? locals.session.user.teamId,
        }),
      "Assignment saved.",
    );
  },
  assignSelf: ({ locals, params }) =>
    run(
      () =>
        locals.clients.ticket.assignTicket({
          ticketId: params.id,
          assigneeId: locals.session.user.sub,
          teamId: locals.session.user.teamId,
        }),
      "Assigned to you.",
    ),
  transition: async ({ locals, params, request }) => {
    const data = await request.formData();
    const toStatus = parseEnum(ticketStatuses, data.get("toStatus"), TicketStatus.UNSPECIFIED);
    if (toStatus === TicketStatus.UNSPECIFIED) {
      return fail(400, { error: "Choose the next status." });
    }
    return run(
      () =>
        locals.clients.ticket.transitionTicket({
          ticketId: params.id,
          toStatus,
          comment: String(data.get("comment") ?? "").trim(),
        }),
      "Status updated.",
    );
  },
  cancel: async ({ locals, params, request }) => {
    const data = await request.formData();
    return run(
      () =>
        locals.clients.ticket.cancelTicket({
          ticketId: params.id,
          reason: String(data.get("reason") ?? "").trim(),
        }),
      "Ticket cancelled.",
    );
  },
  comment: async ({ locals, params, request }) => {
    const data = await request.formData();
    const body = String(data.get("body") ?? "").trim();
    if (!body) {
      return fail(400, { error: "Write a comment first." });
    }
    return run(
      () =>
        locals.clients.ticket.addComment({
          ticketId: params.id,
          body,
          internal: data.get("visibility") === "internal",
          attachmentIds: data.getAll("attachmentId").map(String),
        }),
      "Comment added.",
    );
  },
  linkAsset: async ({ locals, params, request }) => {
    const data = await request.formData();
    const assetId = String(data.get("assetId") ?? "");
    if (!assetId) {
      return fail(400, { error: "Choose a device." });
    }
    return run(() => locals.clients.ticket.linkAsset({ ticketId: params.id, assetId }), "Device linked.");
  },
  unlinkAsset: async ({ locals, params, request }) => {
    const data = await request.formData();
    return run(
      () => locals.clients.ticket.unlinkAsset({ ticketId: params.id, assetId: String(data.get("assetId") ?? "") }),
      "Device unlinked.",
    );
  },
  linkArticle: async ({ locals, params, request }) => {
    const data = await request.formData();
    const articleId = String(data.get("articleId") ?? "");
    if (!articleId) {
      return fail(400, { error: "Choose an article." });
    }
    return run(() => locals.clients.ticket.linkArticle({ ticketId: params.id, articleId }), "Article linked.");
  },
  addWatcher: async ({ locals, params, request }) => {
    const data = await request.formData();
    const userId = String(data.get("userId") ?? "").trim();
    if (!userId) {
      return fail(400, { error: "Choose who should watch." });
    }
    return run(() => locals.clients.ticket.addWatcher({ ticketId: params.id, userId }), "Watcher added.");
  },
  removeWatcher: async ({ locals, params, request }) => {
    const data = await request.formData();
    return run(
      () => locals.clients.ticket.removeWatcher({ ticketId: params.id, userId: String(data.get("userId") ?? "") }),
      "Watcher removed.",
    );
  },
};
