import { call, failed, optional, resolveNames } from "@gamma/common/server";
import { fromDateInput } from "@gamma/common";
import { fail } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, params }) => {
  const { asset, user } = locals.clients;
  const [record, history, agents] = await Promise.all([
    call(asset.getAsset({ assetId: params.id })),
    call(asset.listAssetHistory({ assetId: params.id, pageSize: 100 })),
    optional(user.listAgents({ teamId: "" }).then((r) => r.agents), []),
  ]);
  const names = await resolveNames(locals.clients, [
    record.holderId,
    ...history.entries.map((item) => item.actorId),
    ...history.entries.map((item) => (item.field === "holder_id" ? item.to : "")),
  ]);
  return { asset: record, history: history.entries, agents, names };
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
  assign: async ({ locals, params, request }) => {
    const data = await request.formData();
    const holderId = String(data.get("holderId") ?? "").trim();
    if (!holderId) {
      return fail(400, { error: "Choose who holds the device." });
    }
    return run(() => locals.clients.asset.assignAsset({ assetId: params.id, holderId }), "Device assigned.");
  },
  unassign: ({ locals, params }) =>
    run(() => locals.clients.asset.unassignAsset({ assetId: params.id }), "Device returned to stock."),
  repair: async ({ locals, params, request }) => {
    const data = await request.formData();
    return run(
      () =>
        locals.clients.asset.markInRepair({
          assetId: params.id,
          ticketId: String(data.get("ticketId") ?? "").trim(),
        }),
      "Device is in repair.",
    );
  },
  repaired: async ({ locals, params, request }) => {
    const data = await request.formData();
    return run(
      () =>
        locals.clients.asset.markRepaired({
          assetId: params.id,
          ticketId: String(data.get("ticketId") ?? "").trim(),
        }),
      "Device is repaired.",
    );
  },
  retire: async ({ locals, params, request }) => {
    const data = await request.formData();
    return run(
      () => locals.clients.asset.retireAsset({ assetId: params.id, reason: String(data.get("reason") ?? "").trim() }),
      "Device retired.",
    );
  },
  update: async ({ locals, params, request }) => {
    const data = await request.formData();
    return run(
      () =>
        locals.clients.asset.updateAsset({
          assetId: params.id,
          model: String(data.get("model") ?? "").trim(),
          serial: String(data.get("serial") ?? "").trim(),
          location: String(data.get("location") ?? "").trim(),
          warrantyEnd: fromDateInput(String(data.get("warrantyEnd") ?? "")),
          notes: String(data.get("notes") ?? ""),
        }),
      "Device updated.",
    );
  },
};
