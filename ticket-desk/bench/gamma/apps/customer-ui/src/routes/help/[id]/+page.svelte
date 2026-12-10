<script lang="ts">
  import { enhance } from "$app/forms";
  import { FormMessage, Markdown } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();
  const article = $derived(data.article);
</script>

<svelte:head><title>{article.title}</title></svelte:head>

<div class="stack">
  <p><a href="/help">Help centre</a></p>
  <h1>{article.title}</h1>
  <p class="muted">{article.category}</p>

  <article class="card"><Markdown source={article.body} /></article>

  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  <form method="POST" action="?/rate" use:enhance class="inline-form">
    <span>Was this helpful?</span>
    <button class="btn" type="submit" name="helpful" value="yes">Yes ({article.helpful})</button>
    <button class="btn" type="submit" name="helpful" value="no">No ({article.unhelpful})</button>
  </form>
</div>
