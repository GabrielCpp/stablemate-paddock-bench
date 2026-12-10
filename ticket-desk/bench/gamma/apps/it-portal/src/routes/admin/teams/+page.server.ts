import { call, failed } from "@gamma/common/server";
import { UserRole } from "@gamma/protobuf/user";
import { fail } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals }) => {
  const [teams, users] = await Promise.all([
    call(locals.clients.user.listTeams({})),
    call(locals.clients.user.listUsers({ pageSize: 200 })),
  ]);
  return { teams: teams.teams, staff: users.users.filter((item) => item.role !== UserRole.CUSTOMER) };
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
  create: async ({ locals, request }) => {
    const data = await request.formData();
    const name = String(data.get("name") ?? "").trim();
    if (!name) {
      return fail(400, { error: "Name the team." });
    }
    return run(
      () =>
        locals.clients.user.createTeam({
          name,
          leadId: String(data.get("leadId") ?? ""),
          memberIds: data.getAll("memberId").map(String),
        }),
      "Team created.",
    );
  },
  update: async ({ locals, request }) => {
    const data = await request.formData();
    const teamId = String(data.get("teamId") ?? "");
    return run(async () => {
      await locals.clients.user.updateTeam({
        teamId,
        name: String(data.get("name") ?? "").trim(),
        leadId: String(data.get("leadId") ?? ""),
      });
      await locals.clients.user.setTeamMembers({ teamId, memberIds: data.getAll("memberId").map(String) });
    }, "Team saved.");
  },
};
