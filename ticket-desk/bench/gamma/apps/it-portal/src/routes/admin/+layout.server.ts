import { error } from "@sveltejs/kit";
import type { LayoutServerLoad } from "./$types";

export const load = (({ locals }) => {
  if (locals.session.user.role !== "admin") {
    error(403, "Administrators only");
  }
  return {};
}) satisfies LayoutServerLoad;
