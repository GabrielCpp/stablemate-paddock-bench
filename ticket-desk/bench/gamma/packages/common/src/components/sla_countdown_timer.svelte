<script lang="ts">
  import type { Timestamp } from "@bufbuild/protobuf/wkt";
  import { onMount } from "svelte";
  import { toDate } from "../format";

  let {
    label,
    due_at,
    now = new Date(),
  }: { label?: string; due_at: Timestamp | undefined; now?: Date } = $props();

  let ticked_at = $state<Date | undefined>();

  onMount(() => {
    const timer = setInterval(() => (ticked_at = new Date()), 1000);
    return () => clearInterval(timer);
  });

  function pad(value: number): string {
    return String(value).padStart(2, "0");
  }

  function clock_text(due: Timestamp | undefined, at: Date): string {
    const date = toDate(due);
    if (!date || date.getTime() <= 0) {
      return "--:--:--";
    }
    const seconds = Math.max(0, Math.floor((date.getTime() - at.getTime()) / 1000));
    return `${pad(Math.floor(seconds / 3600))}:${pad(Math.floor((seconds % 3600) / 60))}:${pad(seconds % 60)}`;
  }

  const text = $derived(clock_text(due_at, ticked_at ?? now));
</script>

<span class="chip chip-info sla-countdown-timer" data-testid="sla-countdown-timer">
  {#if label}<strong>{label}</strong>{/if}
  {text}
</span>

<style>
  .sla-countdown-timer {
    font-variant-numeric: tabular-nums;
  }
</style>
