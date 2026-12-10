import { call, optional } from "@gamma/common/server";
import { activeStatuses } from "@gamma/common";
import { ArticleStatus } from "@gamma/protobuf/knowledge";
import type { PageServerLoad } from "./$types";

export const load = (async ({ locals, depends }) => {
  depends("app:notifications");
  const { ticket, knowledge } = locals.clients;
  const mine = await call(ticket.listMyTickets({ pageSize: 100 }));
  const open = mine.tickets.filter((item) => activeStatuses.includes(item.status));
  const suggested = open.length
    ? await optional(knowledge.suggestArticles({ title: open[0].title, category: "" }).then((r) => r.articles), [])
    : [];
  const reading = suggested.length
    ? suggested
    : await optional(
        knowledge.listArticles({ status: ArticleStatus.PUBLISHED, pageSize: 4 }).then((r) => r.articles),
        [],
      );
  return { open, reading: reading.slice(0, 4) };
}) satisfies PageServerLoad;
