<script lang="ts">
  import { AssetCard } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data }: PageProps = $props();
</script>

<svelte:head><title>My devices</title></svelte:head>

<div class="stack">
  <h1>My devices</h1>
  {#each data.assets as asset (asset.id)}
    <div class="card stack">
      <AssetCard {asset} />
      <div><a class="btn" href={`/tickets/new?asset=${asset.id}`}>Report a problem</a></div>
    </div>
  {:else}
    <p class="muted">No devices are assigned to you.</p>
  {/each}
</div>
