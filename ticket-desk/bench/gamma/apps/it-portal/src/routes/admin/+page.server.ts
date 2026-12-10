import { call, failed } from "@gamma/common/server";
import { parseEnum } from "@gamma/common";
import { UserRole } from "@gamma/protobuf/user";
import { fail } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals }) => {
  const [users, teams] = await Promise.all([
    call(locals.clients.user.listUsers({ pageSize: 200 })),
    call(locals.clients.user.listTeams({})),
  ]);
  return {
    users: users.users,
    teamNames: Object.fromEntries(teams.teams.map((team) => [team.id, team.name])),
  };
}) satisfies PageServerLoad;

export const actions: Actions = {
  setRole: async ({ locals, request }) => {
    const data = await request.formData();
    const role = parseEnum(
      [UserRole.CUSTOMER, UserRole.AGENT, UserRole.ADMIN],
      data.get("role"),
      UserRole.UNSPECIFIED,
    );
    const sub = String(data.get("sub") ?? "");
    if (role === UserRole.UNSPECIFIED || !sub) {
      return fail(400, { error: "Choose a role." });
    }
    try {
      await locals.clients.user.setRole({ sub, role });
    } catch (cause) {
      return failed(cause);
    }
    return { notice: "Role saved." };
  },
};
