<script lang="ts">
  import type { Timestamp } from "@bufbuild/protobuf/wkt";
  import { toDate } from "../format";

  let {
    created_at,
    now = new Date(),
    enabled = import.meta.env.VITE_SHOW_TICKET_AGE === "true",
  }: { created_at: Timestamp | undefined; now?: Date; enabled?: boolean } = $props();

  function unit(count: number, name: string): string {
    return `${count} ${name}${count === 1 ? "" : "s"}`;
  }

  function age_text(created: Timestamp | undefined, at: Date): string {
    const date = toDate(created);
    if (!date) {
      return "";
    }
    const minutes = Math.max(0, Math.floor((at.getTime() - date.getTime()) / 60_000));
    if (minutes < 1) {
      return "opened just now";
    }
    if (minutes < 60) {
      return `opened ${unit(minutes, "minute")} ago`;
    }
    const hours = Math.floor(minutes / 60);
    if (hours < 24) {
      return `opened ${unit(hours, "hour")} ago`;
    }
    return `opened ${unit(Math.floor(hours / 24), "day")} ago`;
  }

  const text = $derived(age_text(created_at, now));
</script>

{#if enabled && text}
  <span class="ticket-age-label" data-testid="ticket-age-label">{text}</span>
{/if}

<style>
  .ticket-age-label {
    white-space: nowrap;
  }
</style>
