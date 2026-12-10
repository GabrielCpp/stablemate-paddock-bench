<script lang="ts">
  let {
    title,
    links,
    path,
    userName,
    badge = 0,
  }: {
    title: string;
    links: readonly { href: string; label: string; badge?: number }[];
    path: string;
    userName: string;
    badge?: number;
  } = $props();

  function active(href: string): boolean {
    return href === "/" ? path === "/" : path === href || path.startsWith(`${href}/`);
  }
</script>

<header class="app-header">
  <span class="app-title">{title}</span>
  <nav>
    {#each links as link (link.href)}
      <a href={link.href} class:active={active(link.href)} aria-current={active(link.href) ? "page" : undefined}>
        {link.label}
        {#if link.badge}<span class="count">{link.badge}</span>{/if}
      </a>
    {/each}
  </nav>
  <span class="muted">{userName}</span>
  <form method="POST" action="/auth/logout">
    <button class="btn" type="submit">Sign out</button>
  </form>
</header>
