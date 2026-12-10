<script lang="ts">
  import type { TicketPriority } from "@gamma/protobuf/ticket";
  import { priorityLabels, priorityTones } from "../domain";

  let { priority }: { priority: TicketPriority } = $props();
</script>

<span class="chip chip-{priorityTones[priority]}" data-testid="priority-chip">{priorityLabels[priority]}</span>
