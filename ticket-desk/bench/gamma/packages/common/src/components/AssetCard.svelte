<script lang="ts">
  import type { Asset } from "@gamma/protobuf/asset";
  import { assetKindLabels, assetStatusLabels, assetStatusTones } from "../domain";

  let { asset, href, holderName }: { asset: Asset; href?: string; holderName?: string } = $props();
</script>

<svelte:element this={href ? "a" : "div"} class="ticket-card asset-card" {href}>
  <div class="ticket-card-head">
    <span class="ticket-card-title">{asset.model}</span>
    <span class="badge badge-{assetStatusTones[asset.status]}">{assetStatusLabels[asset.status]}</span>
  </div>
  <div class="ticket-card-meta">
    <span>{asset.tag}</span>
    <span>{assetKindLabels[asset.kind]}</span>
    <span>{asset.location}</span>
    {#if holderName}
      <span>held by {holderName}</span>
    {/if}
  </div>
</svelte:element>
