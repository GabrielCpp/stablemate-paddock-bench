<script lang="ts">
  import { untrack } from "svelte";
  import { SelectField, TicketCard, statusLabels, ticketStatuses } from "@gamma/common";
  import { TicketStatus } from "@gamma/protobuf/ticket";
  import type { PageProps } from "./$types";

  let { data }: PageProps = $props();

  const options = [
    { value: TicketStatus.UNSPECIFIED, label: "Any status" },
    ...ticketStatuses.map((value) => ({ value, label: statusLabels[value] })),
  ];
  let selected = $state(untrack(() => data.status));
</script>

<svelte:head><title>My tickets</title></svelte:head>

<div class="stack">
  <div class="row">
    <h1>My tickets</h1>
    <a class="btn btn-primary" href="/tickets/new">New ticket</a>
  </div>

  <form method="GET" class="inline-form">
    <SelectField label="Status" name="status" bind:value={selected} {options} />
    <button class="btn" type="submit">Filter</button>
  </form>

  {#if data.tickets.length === 0}
    <p class="muted">No tickets match.</p>
  {:else}
    <ul class="ticket-list">
      {#each data.tickets as ticket (ticket.id)}
        <li>
          <TicketCard
            {ticket}
            href={`/tickets/${ticket.id}`}
            assigneeName={data.names[ticket.assigneeId]}
          />
        </li>
      {/each}
    </ul>
  {/if}
</div>
