<script lang="ts">
  import { afterNavigate, invalidate } from "$app/navigation";
  import { page } from "$app/state";
  import { AppHeader } from "@gamma/common";
  import "@gamma/common/styles.css";
  import { onMount } from "svelte";
  import type { LayoutProps } from "./$types";

  let { data, children }: LayoutProps = $props();

  let toast = $state("");

  const links = $derived([
    { href: "/", label: "Home" },
    { href: "/tickets", label: "My tickets" },
    { href: "/tickets/new", label: "New ticket" },
    { href: "/help", label: "Help centre" },
    { href: "/devices", label: "My devices" },
    { href: "/inbox", label: "Inbox", badge: data.unread },
    { href: "/settings", label: "Settings" },
  ]);

  onMount(() => {
    const source = new EventSource("/api/notifications/stream");
    let hide: ReturnType<typeof setTimeout> | undefined;
    source.onmessage = (message) => {
      const item = JSON.parse(message.data) as { title: string };
      toast = item.title;
      clearTimeout(hide);
      hide = setTimeout(() => (toast = ""), 6000);
      void invalidate("app:notifications");
    };
    return () => {
      source.close();
      clearTimeout(hide);
    };
  });

  afterNavigate(() => {
    toast = "";
  });
</script>

<AppHeader title="Ticket Desk" {links} path={page.url.pathname} userName={data.user.name || data.user.email} />

<main class="container">
  {@render children()}
</main>

{#if toast}
  <div class="toast" role="status">{toast}</div>
{/if}
