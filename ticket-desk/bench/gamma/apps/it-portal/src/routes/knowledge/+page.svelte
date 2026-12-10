<script lang="ts">
  import {
    ArticleCard,
    articleCategories,
    articleStatusLabels,
  } from "@gamma/common";
  import { ArticleStatus } from "@gamma/protobuf/knowledge";
  import type { PageProps } from "./$types";

  let { data }: PageProps = $props();

  const statuses = [ArticleStatus.DRAFT, ArticleStatus.PUBLISHED, ArticleStatus.ARCHIVED];
</script>

<svelte:head><title>Knowledge</title></svelte:head>

<div class="stack">
  <div class="row">
    <h1>Knowledge</h1>
    <a class="btn btn-primary" href="/knowledge/new">New article</a>
  </div>

  <form method="GET" class="inline-form" role="search">
    <input type="search" name="q" value={data.query} placeholder="Search articles" aria-label="Search articles" />
    <select name="status" aria-label="Status">
      <option value="">Any status</option>
      {#each statuses as value (value)}
        <option {value} selected={data.status === value}>{articleStatusLabels[value]}</option>
      {/each}
    </select>
    <select name="category" aria-label="Category">
      <option value="">Any category</option>
      {#each articleCategories as value (value)}
        <option {value} selected={data.category === value}>{value}</option>
      {/each}
    </select>
    <button class="btn btn-primary" type="submit">Apply</button>
  </form>

  <div class="grid-cards">
    {#each data.articles as article (article.id)}
      <ArticleCard {article} href={`/knowledge/${article.id}`} showStatus />
    {:else}
      <p class="muted">No articles match.</p>
    {/each}
  </div>
</div>
