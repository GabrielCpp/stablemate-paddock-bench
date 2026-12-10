<script lang="ts">
  import { enhance } from "$app/forms";
  import { FormMessage, articleStatusLabels } from "@gamma/common";
  import { ArticleStatus } from "@gamma/protobuf/knowledge";
  import ArticleEditor from "$lib/ArticleEditor.svelte";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();
  const article = $derived(data.article);
</script>

<svelte:head><title>{article.title}</title></svelte:head>

<div class="stack">
  <p><a href="/knowledge">Knowledge</a></p>
  <div class="row">
    <h1>{article.title}</h1>
    <span class="chip chip-neutral">{articleStatusLabels[article.status]}</span>
  </div>
  <div class="strip">
    <span>Helpful {article.helpful}</span>
    <span>Not helpful {article.unhelpful}</span>
    <span>{data.tickets.length} linked tickets</span>
  </div>

  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  <div class="row-tight">
    {#if article.status !== ArticleStatus.PUBLISHED}
      <form method="POST" action="?/publish" use:enhance>
        <button class="btn btn-primary" type="submit">Publish</button>
      </form>
    {/if}
    {#if article.status !== ArticleStatus.ARCHIVED}
      <form method="POST" action="?/archive" use:enhance>
        <button class="btn" type="submit">Archive</button>
      </form>
    {/if}
  </div>

  {#key article.updatedAt?.seconds}
    <ArticleEditor
      action="?/save"
      title={article.title}
      body={article.body}
      category={article.category}
      tags={article.tags}
    />
  {/key}

  <section class="stack">
    <h2>Linked tickets</h2>
    <ul>
      {#each data.tickets as item (item.id)}
        <li><a href={`/tickets/${item.id}`}>{item.id} {item.title}</a></li>
      {:else}
        <li class="muted">No ticket uses this article.</li>
      {/each}
    </ul>
  </section>
</div>
