import { failed } from "@gamma/common/server";
import { fail, redirect } from "@sveltejs/kit";
import type { Actions } from "./$types";

export const actions: Actions = {
  create: async ({ locals, request }) => {
    const data = await request.formData();
    const title = String(data.get("title") ?? "").trim();
    const body = String(data.get("body") ?? "").trim();
    if (!title || !body) {
      return fail(400, { error: "A title and a body are required." });
    }
    let id = "";
    try {
      const created = await locals.clients.knowledge.createArticle({
        title,
        body,
        category: String(data.get("category") ?? "other"),
        tags: String(data.get("tags") ?? "")
          .split(",")
          .map((tag) => tag.trim())
          .filter(Boolean),
      });
      id = created.id;
    } catch (cause) {
      return failed(cause);
    }
    redirect(303, `/knowledge/${id}`);
  },
};
