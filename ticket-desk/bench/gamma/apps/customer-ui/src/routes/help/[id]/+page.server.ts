import { call, failed } from "@gamma/common/server";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, params }) => {
  const article = await call(locals.clients.knowledge.getArticle({ articleId: params.id }));
  return { article };
}) satisfies PageServerLoad;

export const actions: Actions = {
  rate: async ({ locals, params, request }) => {
    const data = await request.formData();
    try {
      await locals.clients.knowledge.rateArticle({
        articleId: params.id,
        helpful: data.get("helpful") === "yes",
      });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Thanks for the feedback." };
  },
};
