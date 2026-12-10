<script lang="ts">
  import type { Article } from "@gamma/protobuf/knowledge";
  import { ArticleStatus } from "@gamma/protobuf/knowledge";
  import { articleStatusLabels } from "../domain";

  let { article, href, showStatus = false }: { article: Article; href: string; showStatus?: boolean } = $props();

  const excerpt = $derived(article.body.replace(/[#*`>\-\[\]]/g, "").slice(0, 140));
</script>

<a class="ticket-card article-card" {href}>
  <div class="ticket-card-head">
    <span class="ticket-card-title">{article.title}</span>
    {#if showStatus}
      <span class="chip chip-{article.status === ArticleStatus.PUBLISHED ? 'success' : 'muted'}">{articleStatusLabels[article.status]}</span>
    {/if}
  </div>
  <p class="muted article-excerpt">{excerpt}</p>
  <div class="ticket-card-meta">
    <span>{article.category}</span>
    <span>{article.helpful} found this helpful</span>
  </div>
</a>
