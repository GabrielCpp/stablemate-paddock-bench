<script lang="ts">
  import { formatDateTime } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data }: PageProps = $props();
</script>

<svelte:head><title>Audit log</title></svelte:head>

<div class="stack">
  <h1>Audit log</h1>

  <form method="GET" class="inline-form" role="search">
    <select name="objectKind" aria-label="Object kind">
      {#each data.objectKinds as kind (kind)}
        <option value={kind} selected={data.objectKind === kind}>{kind}</option>
      {/each}
    </select>
    <input name="objectId" value={data.objectId} placeholder="Object id" aria-label="Object id" required />
    <input name="actor" value={data.actor} placeholder="Actor" aria-label="Actor" />
    <input name="action" value={data.action} placeholder="Action" aria-label="Action" />
    <button class="btn btn-primary" type="submit">Show</button>
  </form>

  {#if !data.objectId}
    <p class="muted">Enter a ticket, device or user id to read its chain of changes.</p>
  {:else}
    <table data-testid="audit-events">
      <thead><tr><th>When</th><th>Actor</th><th>Action</th><th>Source</th><th>Change</th></tr></thead>
      <tbody>
        {#each data.events as event (event.id)}
          <tr>
            <td>{formatDateTime(event.at)}</td>
            <td>{event.actor}</td>
            <td>{event.action}</td>
            <td>{event.source}</td>
            <td>
              <details>
                <summary>Before and after</summary>
                <pre>{event.beforeJson || "none"}</pre>
                <pre>{event.afterJson || "none"}</pre>
              </details>
            </td>
          </tr>
        {:else}
          <tr><td class="muted" colspan="5">No events for that object.</td></tr>
        {/each}
      </tbody>
    </table>
  {/if}
</div>
