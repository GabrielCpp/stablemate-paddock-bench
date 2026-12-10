import { call, failed, optional } from "@gamma/common/server";
import { fail } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, params }) => {
  const { knowledge, ticket } = locals.clients;
  const article = await call(knowledge.getArticle({ articleId: params.id }));
  const linked = await optional(knowledge.listArticleTickets({ articleId: params.id }).then((r) => r.ticketIds), []);
  const tickets = await Promise.all(
    linked.map(async (id) => {
      const reply = await optional(ticket.getTicket({ ticketId: id }), undefined);
      return { id, title: reply?.ticket?.title ?? id };
    }),
  );
  return { article, tickets };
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
  save: async ({ locals, params, request }) => {
    const data = await request.formData();
    const title = String(data.get("title") ?? "").trim();
    const body = String(data.get("body") ?? "").trim();
    if (!title || !body) {
      return fail(400, { error: "A title and a body are required." });
    }
    return run(
      () =>
        locals.clients.knowledge.updateArticle({
          articleId: params.id,
          title,
          body,
          category: String(data.get("category") ?? ""),
          tags: String(data.get("tags") ?? "")
            .split(",")
            .map((tag) => tag.trim())
            .filter(Boolean),
        }),
      "Article saved.",
    );
  },
  publish: ({ locals, params }) =>
    run(() => locals.clients.knowledge.publishArticle({ articleId: params.id }), "Article published."),
  archive: ({ locals, params }) =>
    run(() => locals.clients.knowledge.archiveArticle({ articleId: params.id }), "Article archived."),
};
