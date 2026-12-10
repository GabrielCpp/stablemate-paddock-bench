<script lang="ts">
  import { page } from "$app/state";
  import type { LayoutProps } from "./$types";

  let { children }: LayoutProps = $props();

  const tabs = [
    { href: "/admin", label: "Users and roles" },
    { href: "/admin/teams", label: "Teams" },
    { href: "/admin/sla", label: "SLA policies" },
    { href: "/admin/reports", label: "Scheduled reports" },
    { href: "/admin/audit", label: "Audit log" },
  ];
</script>

<div class="stack">
  <nav class="row-tight" aria-label="Admin">
    {#each tabs as tab (tab.href)}
      <a
        class="btn"
        href={tab.href}
        aria-current={page.url.pathname === tab.href ? "page" : undefined}
      >
        {tab.label}
      </a>
    {/each}
  </nav>
  {@render children()}
</div>
