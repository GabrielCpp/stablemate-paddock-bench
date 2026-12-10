import { call, optional } from "@gamma/common/server";
import { fromDateInput, toDateInput } from "@gamma/common";
import { timestampFromDate } from "@bufbuild/protobuf/wkt";
import type { PageServerLoad } from "./$types";

const day = 24 * 60 * 60 * 1000;

export const load = (async ({ locals, url }) => {
  const now = new Date();
  const to = fromDateInput(url.searchParams.get("to") ?? "") ?? timestampFromDate(new Date(now.getTime() + day));
  const from =
    fromDateInput(url.searchParams.get("from") ?? "") ?? timestampFromDate(new Date(now.getTime() - 30 * day));
  const period = { from, to };
  const { reporting, user } = locals.clients;
  const [queue, workload, sla, teams] = await Promise.all([
    call(reporting.getQueueReport({ period })),
    call(reporting.getAgentWorkload({})),
    call(reporting.getSlaReport({ period, teamId: "" })),
    optional(user.listTeams({}).then((r) => r.teams), []),
  ]);
  return {
    queue,
    workload: workload.agents,
    sla: sla.teams,
    teamNames: Object.fromEntries(teams.map((team) => [team.id, team.name])),
    from: toDateInput(from),
    to: toDateInput(to),
  };
}) satisfies PageServerLoad;
