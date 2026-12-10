import { call } from "@gamma/common/server";
import { articleCategories, parseEnum } from "@gamma/common";
import { ArticleStatus } from "@gamma/protobuf/knowledge";
import type { PageServerLoad } from "./$types";

const statuses = [ArticleStatus.DRAFT, ArticleStatus.PUBLISHED, ArticleStatus.ARCHIVED] as const;

export const load = (async ({ locals, url }) => {
  const query = (url.searchParams.get("q") ?? "").trim();
  const status = parseEnum(statuses, url.searchParams.get("status"), ArticleStatus.UNSPECIFIED);
  const requested = url.searchParams.get("category") ?? "";
  const category = articleCategories.includes(requested) ? requested : "";
  const { knowledge } = locals.clients;
  const reply = query
    ? await call(knowledge.searchArticles({ query, pageSize: 100 }))
    : await call(knowledge.listArticles({ status, category, pageSize: 100 }));
  const articles = reply.articles.filter(
    (item) =>
      (status === ArticleStatus.UNSPECIFIED || item.status === status) && (!category || item.category === category),
  );
  return { articles, query, status, category };
}) satisfies PageServerLoad;
