<script lang="ts">
  import type { Ticket } from "@gamma/protobuf/ticket";
  import { categoryLabels } from "../domain";
  import PriorityChip from "./PriorityChip.svelte";
  import StatusBadge from "./StatusBadge.svelte";
  import TicketAgeLabel from "./ticket_age_label.svelte";

  let {
    ticket,
    href,
    assigneeName,
    now = new Date(),
  }: { ticket: Ticket; href: string; assigneeName?: string; now?: Date } = $props();
</script>

<a class="ticket-card" {href}>
  <div class="ticket-card-head">
    <span class="ticket-card-title">{ticket.id} {ticket.title}</span>
    <span class="row-tight">
      <PriorityChip priority={ticket.priority} />
      <StatusBadge status={ticket.status} />
    </span>
  </div>
  <div class="ticket-card-meta">
    <span>{categoryLabels[ticket.category]}</span>
    <TicketAgeLabel created_at={ticket.createdAt} {now} />
    {#if assigneeName}
      <span>assigned to {assigneeName}</span>
    {:else if ticket.assigneeId}
      <span>assigned to {ticket.assigneeId}</span>
    {:else}
      <span>unassigned</span>
    {/if}
  </div>
</a>
