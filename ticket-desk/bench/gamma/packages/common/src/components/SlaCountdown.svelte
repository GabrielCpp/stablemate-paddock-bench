<script lang="ts">
  import type { Timestamp } from "@bufbuild/protobuf/wkt";
  import { onMount } from "svelte";
  import { formatDuration, slaRemainingMinutes } from "../format";

  let {
    label,
    due,
    breached = false,
    paused = false,
    stopped = false,
    now = new Date(),
  }: {
    label?: string;
    due: Timestamp | undefined;
    breached?: boolean;
    paused?: boolean;
    stopped?: boolean;
    now?: Date;
  } = $props();

  let tick = $state<Date | undefined>();

  onMount(() => {
    const timer = setInterval(() => (tick = new Date()), 30_000);
    return () => clearInterval(timer);
  });

  const remaining = $derived(slaRemainingMinutes(due, tick ?? now));
  const tone = $derived(
    stopped ? "muted" : breached || (remaining !== undefined && remaining < 0) ? "danger" : paused ? "muted" : remaining !== undefined && remaining < 60 ? "warning" : "info",
  );
  const text = $derived.by(() => {
    if (remaining === undefined) {
      return "no deadline";
    }
    if (stopped) {
      return "met";
    }
    if (paused) {
      return `paused, ${formatDuration(remaining)} left`;
    }
    if (breached || remaining < 0) {
      return `breached ${formatDuration(Math.abs(remaining))} ago`;
    }
    return `due in ${formatDuration(remaining)}`;
  });
</script>

<span class="chip chip-{tone}" data-testid="sla-countdown">
  {#if label}<strong>{label}</strong>{/if}
  {text}
</span>
