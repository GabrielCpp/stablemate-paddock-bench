import { call, failed, resolveNames } from "@gamma/common/server";
import { assetKinds, assetStatuses, fromDateInput, parseEnum } from "@gamma/common";
import { AssetKind, AssetStatus } from "@gamma/protobuf/asset";
import { fail, redirect } from "@sveltejs/kit";
import type { Actions, PageServerLoad } from "./$types";

export const load = (async ({ locals, url }) => {
  const { asset } = locals.clients;
  const query = (url.searchParams.get("q") ?? "").trim();
  const kind = parseEnum(assetKinds, url.searchParams.get("kind"), AssetKind.UNSPECIFIED);
  const status = parseEnum(assetStatuses, url.searchParams.get("status"), AssetStatus.UNSPECIFIED);
  const reply = query
    ? await call(asset.searchAssets({ query, pageSize: 100 }))
    : await call(asset.listAssets({ kind, status, pageSize: 100 }));
  const assets = reply.assets.filter(
    (item) =>
      (kind === AssetKind.UNSPECIFIED || item.kind === kind) &&
      (status === AssetStatus.UNSPECIFIED || item.status === status),
  );
  const names = await resolveNames(
    locals.clients,
    assets.map((item) => item.holderId),
  );
  return { assets, names, query, kind, status };
}) satisfies PageServerLoad;

export const actions: Actions = {
  create: async ({ locals, request }) => {
    const data = await request.formData();
    const tag = String(data.get("tag") ?? "").trim();
    const model = String(data.get("model") ?? "").trim();
    if (!tag || !model) {
      return fail(400, { error: "A tag and a model are required." });
    }
    let id = "";
    try {
      const created = await locals.clients.asset.createAsset({
        tag,
        model,
        kind: parseEnum(assetKinds, data.get("kind"), AssetKind.LAPTOP),
        serial: String(data.get("serial") ?? "").trim(),
        location: String(data.get("location") ?? "").trim(),
        purchaseDate: fromDateInput(String(data.get("purchaseDate") ?? "")),
        warrantyEnd: fromDateInput(String(data.get("warrantyEnd") ?? "")),
        notes: String(data.get("notes") ?? ""),
      });
      id = created.id;
    } catch (cause) {
      return failed(cause);
    }
    redirect(303, `/assets/${id}`);
  },
};

