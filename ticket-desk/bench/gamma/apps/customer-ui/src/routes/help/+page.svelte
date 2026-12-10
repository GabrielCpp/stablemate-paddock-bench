<script lang="ts">
  import { ArticleCard, articleCategories } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data }: PageProps = $props();
</script>

<svelte:head><title>Help centre</title></svelte:head>

<div class="stack">
  <h1>Help centre</h1>

  <form method="GET" class="inline-form" role="search">
    <input type="search" name="q" value={data.query} placeholder="Search articles" aria-label="Search articles" />
    <select name="category" aria-label="Category">
      <option value="">All categories</option>
      {#each articleCategories as item (item)}
        <option value={item} selected={item === data.category}>{item}</option>
      {/each}
    </select>
    <button class="btn" type="submit">Search</button>
  </form>

  <div class="grid-cards">
    {#each data.articles as article (article.id)}
      <ArticleCard {article} href={`/help/${article.id}`} />
    {:else}
      <p class="muted">No articles found.</p>
    {/each}
  </div>
</div>
