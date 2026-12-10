<script lang="ts">
  import { FormMessage } from "@gamma/common";
  import ArticleEditor from "$lib/ArticleEditor.svelte";
  import type { PageProps } from "./$types";

  let { form }: PageProps = $props();
</script>

<svelte:head><title>New article</title></svelte:head>

<div class="stack">
  <p><a href="/knowledge">Knowledge</a></p>
  <h1>New article</h1>
  <FormMessage error={form && "error" in form ? String(form.error) : null} />
  <ArticleEditor action="?/create" submit="Create draft" />
</div>
