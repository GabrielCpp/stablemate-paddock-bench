import { call } from "@gamma/common/server";
import { ArticleStatus } from "@gamma/protobuf/knowledge";
import type { PageServerLoad } from "./$types";

export const load = (async ({ locals, url }) => {
  const query = (url.searchParams.get("q") ?? "").trim();
  const category = url.searchParams.get("category") ?? "";
  const { knowledge } = locals.clients;
  const reply = query
    ? await call(knowledge.searchArticles({ query, pageSize: 50 }))
    : await call(knowledge.listArticles({ status: ArticleStatus.PUBLISHED, category, pageSize: 50 }));
  const articles = reply.articles.filter(
    (item) => item.status === ArticleStatus.PUBLISHED && (!category || item.category === category),
  );
  return { articles, query, category };
}) satisfies PageServerLoad;
