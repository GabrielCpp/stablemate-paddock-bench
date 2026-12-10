import { call, failed, optional } from "@gamma/common/server";
import { categoryKeys, customerPriorities, parseEnum, ticketCategories } from "@gamma/common";
import { TicketCategory, TicketPriority } from "@gamma/protobuf/ticket";
import { fail, redirect } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, url }) => {
  const assets = await call(locals.clients.asset.listMyAssets({}));
  const wanted = url.searchParams.get("asset") ?? "";
  return {
    assets: assets.assets,
    assetId: assets.assets.some((item) => item.id === wanted) ? wanted : "",
    category: wanted ? TicketCategory.HARDWARE : TicketCategory.SOFTWARE,
  };
}) satisfies PageServerLoad;

export const actions: Actions = {
  suggest: async ({ locals, request }) => {
    const data = await request.formData();
    const title = String(data.get("title") ?? "").trim();
    if (title.length < 3) {
      return { suggestions: [] };
    }
    const category = parseEnum(ticketCategories, data.get("category"), TicketCategory.OTHER);
    const reply = await optional(
      locals.clients.knowledge.suggestArticles({ title, category: categoryKeys[category] }),
      undefined,
    );
    return {
      suggestions: (reply?.articles ?? []).map((item) => ({ id: item.id, title: item.title })),
    };
  },
  create: async ({ locals, request }) => {
    const data = await request.formData();
    const title = String(data.get("title") ?? "").trim();
    if (!title) {
      return fail(400, { error: "A title is required." });
    }
    let id = "";
    try {
      const created = await locals.clients.ticket.createTicket({
        title,
        description: String(data.get("description") ?? ""),
        category: parseEnum(ticketCategories, data.get("category"), TicketCategory.OTHER),
        priority: parseEnum(customerPriorities, data.get("priority"), TicketPriority.NORMAL),
        assetIds: data.getAll("assetId").map(String).filter(Boolean),
        attachmentIds: data.getAll("attachmentId").map(String),
        onBehalfOf: "",
        tags: [],
      });
      id = created.id;
    } catch (cause) {
      return failed(cause);
    }
    redirect(303, `/tickets/${id}`);
  },
};
