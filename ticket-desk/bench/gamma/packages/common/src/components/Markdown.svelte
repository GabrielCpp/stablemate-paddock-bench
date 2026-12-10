<script lang="ts">
  import { renderMarkdown } from "../markdown";

  let { source }: { source: string } = $props();
</script>

<div class="markdown">{@html renderMarkdown(source)}</div>
