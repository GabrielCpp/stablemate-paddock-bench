<script lang="ts">
  import { ArticleCard, TicketCard } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data }: PageProps = $props();
  const layoutUnread = $derived(data.unread);
</script>

<svelte:head><title>Home</title></svelte:head>

<div class="stack">
  <h1>Hello, {data.user.name || data.user.email}</h1>

  <div class="strip">
    <span>{data.open.length} open {data.open.length === 1 ? "ticket" : "tickets"}</span>
    <a href="/inbox">{layoutUnread} unread {layoutUnread === 1 ? "notification" : "notifications"}</a>
    <a class="btn btn-primary" href="/tickets/new">Open a ticket</a>
  </div>

  <section class="stack">
    <h2>Open tickets</h2>
    {#if data.open.length === 0}
      <p class="muted">Nothing is open. Tell us when something breaks.</p>
    {:else}
      <ul class="ticket-list">
        {#each data.open as ticket (ticket.id)}
          <li><TicketCard {ticket} href={`/tickets/${ticket.id}`} /></li>
        {/each}
      </ul>
    {/if}
  </section>

  <section class="stack">
    <h2>Suggested reading</h2>
    <div class="grid-cards">
      {#each data.reading as article (article.id)}
        <ArticleCard {article} href={`/help/${article.id}`} />
      {:else}
        <p class="muted">No articles yet.</p>
      {/each}
    </div>
  </section>
</div>
