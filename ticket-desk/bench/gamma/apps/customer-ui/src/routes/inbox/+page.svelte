<script lang="ts">
  import { enhance } from "$app/forms";
  import { FormMessage, formatDateTime } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();
</script>

<svelte:head><title>Inbox</title></svelte:head>

<div class="stack">
  <div class="row">
    <h1>Inbox</h1>
    <form method="POST" action="?/readAll" use:enhance>
      <button class="btn" type="submit">Mark all as read</button>
    </form>
  </div>

  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  <ul class="ticket-list">
    {#each data.notifications as item (item.id)}
      <li class="card" class:muted={item.read}>
        <div class="row">
          <strong>{item.title}</strong>
          <span class="muted">{formatDateTime(item.createdAt)}</span>
        </div>
        <p>{item.body}</p>
        <div class="row-tight">
          {#if item.ticketId}<a href={`/tickets/${item.ticketId}`}>Open ticket</a>{/if}
          {#if !item.read}
            <form method="POST" action="?/read" use:enhance>
              <input type="hidden" name="id" value={item.id} />
              <button class="btn" type="submit">Mark as read</button>
            </form>
          {/if}
        </div>
      </li>
    {:else}
      <li class="muted">Nothing here yet.</li>
    {/each}
  </ul>
</div>
