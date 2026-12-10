<script lang="ts">
  import { enhance } from "$app/forms";
  import {
    FormMessage,
    TextAreaField,
    TextField,
    assetKindLabels,
    assetStatusLabels,
    assetStatusTones,
    formatDate,
    formatDateTime,
    toDateInput,
  } from "@gamma/common";
  import { AssetStatus } from "@gamma/protobuf/asset";
  import { untrack } from "svelte";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();

  const asset = $derived(data.asset);
  let model = $state(untrack(() => data.asset.model));
  let serial = $state(untrack(() => data.asset.serial));
  let location = $state(untrack(() => data.asset.location));
  let warrantyEnd = $state(untrack(() => toDateInput(data.asset.warrantyEnd)));
  let notes = $state(untrack(() => data.asset.notes));
</script>

<svelte:head><title>{asset.tag}</title></svelte:head>

<div class="stack">
  <p><a href="/assets">Assets</a></p>
  <div class="row">
    <h1>{asset.tag} {asset.model}</h1>
    <span class={`badge badge-${assetStatusTones[asset.status]}`}>{assetStatusLabels[asset.status]}</span>
  </div>

  <div class="strip">
    <span>{assetKindLabels[asset.kind]}</span>
    <span>Serial {asset.serial || "none"}</span>
    <span>Location {asset.location || "unknown"}</span>
    <span>Holder {data.names[asset.holderId] ?? (asset.holderId || "nobody")}</span>
    <span>Warranty ends {formatDate(asset.warrantyEnd)}</span>
  </div>

  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  {#if asset.status !== AssetStatus.RETIRED}
    <section class="card stack">
      <h2>Actions</h2>
      <form method="POST" action="?/assign" use:enhance class="inline-form">
        <label class="field-label" for="holder">Holder</label>
        <input id="holder" name="holderId" list="holders" placeholder="User id" />
        <datalist id="holders">
          {#each data.agents as agent (agent.sub)}
            <option value={agent.sub}>{agent.name || agent.email}</option>
          {/each}
        </datalist>
        <button class="btn" type="submit">Assign</button>
      </form>
      {#if asset.holderId}
        <form method="POST" action="?/unassign" use:enhance>
          <button class="btn" type="submit">Return to stock</button>
        </form>
      {/if}
      {#if asset.status === AssetStatus.IN_REPAIR}
        <form method="POST" action="?/repaired" use:enhance class="inline-form">
          <input name="ticketId" placeholder="Ticket" aria-label="Ticket" />
          <button class="btn" type="submit">Mark repaired</button>
        </form>
      {:else}
        <form method="POST" action="?/repair" use:enhance class="inline-form">
          <input name="ticketId" placeholder="Ticket" aria-label="Ticket" />
          <button class="btn" type="submit">Send to repair</button>
        </form>
      {/if}
      <form method="POST" action="?/retire" use:enhance class="inline-form">
        <input name="reason" placeholder="Reason" aria-label="Reason to retire" />
        <button class="btn btn-danger" type="submit">Retire</button>
      </form>
    </section>

    <form method="POST" action="?/update" use:enhance class="card stack">
      <h2>Details</h2>
      <div class="grid-2">
        <TextField label="Model" name="model" bind:value={model} />
        <TextField label="Serial" name="serial" bind:value={serial} />
        <TextField label="Location" name="location" bind:value={location} />
        <TextField label="Warranty ends" name="warrantyEnd" type="date" bind:value={warrantyEnd} />
      </div>
      <TextAreaField label="Notes" name="notes" bind:value={notes} />
      <div><button class="btn btn-primary" type="submit">Save</button></div>
    </form>
  {/if}

  <section class="stack">
    <h2>History</h2>
    <table>
      <thead><tr><th>When</th><th>Who</th><th>Field</th><th>From</th><th>To</th><th>Ticket</th></tr></thead>
      <tbody>
        {#each data.history as entry (entry.id)}
          <tr>
            <td>{formatDateTime(entry.at)}</td>
            <td>{data.names[entry.actorId] ?? entry.actorId}</td>
            <td>{entry.field}</td>
            <td>{entry.from}</td>
            <td>{entry.to}</td>
            <td>{#if entry.ticketId}<a href={`/tickets/${entry.ticketId}`}>{entry.ticketId}</a>{/if}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </section>
</div>
