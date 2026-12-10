<script lang="ts">
  import { enhance } from "$app/forms";
  import {
    DataTable,
    FormMessage,
    SelectField,
    TextAreaField,
    TextField,
    assetKindLabels,
    assetKinds,
    assetStatusLabels,
    assetStatuses,
  } from "@gamma/common";
  import { AssetKind, type Asset } from "@gamma/protobuf/asset";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();

  let kind = $state(AssetKind.LAPTOP);
  let tag = $state("");
  let model = $state("");
  let serial = $state("");
  let location = $state("");
  let purchaseDate = $state("");
  let warrantyEnd = $state("");
  let notes = $state("");

  const columns = [
    { key: "tag", label: "Tag", text: (row: Asset) => row.tag, cell: link },
    { key: "kind", label: "Kind", text: (row: Asset) => assetKindLabels[row.kind] },
    { key: "model", label: "Model", text: (row: Asset) => row.model },
    { key: "status", label: "Status", text: (row: Asset) => assetStatusLabels[row.status] },
    { key: "holder", label: "Holder", text: (row: Asset) => data.names[row.holderId] ?? "" },
    { key: "location", label: "Location", text: (row: Asset) => row.location },
  ];
  const kindOptions = assetKinds.map((value) => ({ value, label: assetKindLabels[value] }));
</script>

{#snippet link(row: Asset)}
  <a href={`/assets/${row.id}`}>{row.tag}</a>
{/snippet}

<svelte:head><title>Assets</title></svelte:head>

<div class="stack">
  <h1>Assets</h1>

  <form method="GET" class="inline-form" role="search">
    <input type="search" name="q" value={data.query} placeholder="Search assets" aria-label="Search assets" />
    <select name="kind" aria-label="Kind">
      <option value="">Any kind</option>
      {#each assetKinds as value (value)}
        <option {value} selected={data.kind === value}>{assetKindLabels[value]}</option>
      {/each}
    </select>
    <select name="status" aria-label="Status">
      <option value="">Any status</option>
      {#each assetStatuses as value (value)}
        <option {value} selected={data.status === value}>{assetStatusLabels[value]}</option>
      {/each}
    </select>
    <button class="btn btn-primary" type="submit">Apply</button>
  </form>

  <FormMessage error={form && "error" in form ? String(form.error) : null} />

  <DataTable {columns} rows={data.assets} rowKey={(row) => row.id} empty="No assets match." />

  <details class="card">
    <summary>Add an asset</summary>
    <form method="POST" action="?/create" use:enhance class="stack">
      <div class="grid-2">
        <TextField label="Tag" name="tag" bind:value={tag} required />
        <SelectField label="Kind" name="kind" bind:value={kind} options={kindOptions} />
        <TextField label="Model" name="model" bind:value={model} required />
        <TextField label="Serial" name="serial" bind:value={serial} />
        <TextField label="Location" name="location" bind:value={location} />
        <TextField label="Purchased" name="purchaseDate" type="date" bind:value={purchaseDate} />
        <TextField label="Warranty ends" name="warrantyEnd" type="date" bind:value={warrantyEnd} />
      </div>
      <TextAreaField label="Notes" name="notes" bind:value={notes} />
      <div><button class="btn btn-primary" type="submit">Create asset</button></div>
    </form>
  </details>
</div>
