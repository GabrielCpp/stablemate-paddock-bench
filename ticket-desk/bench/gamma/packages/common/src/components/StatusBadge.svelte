<script lang="ts">
  import type { TicketStatus } from "@gamma/protobuf/ticket";
  import { statusLabels, statusTones } from "../domain";

  let { status }: { status: TicketStatus } = $props();
</script>

<span class="badge badge-{statusTones[status]}" data-testid="status-badge">{statusLabels[status]}</span>
