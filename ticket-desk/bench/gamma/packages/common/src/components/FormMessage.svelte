<script lang="ts">
  let { error, notice }: { error?: string | null; notice?: string | null } = $props();
</script>

{#if error}
  <p class="error" role="alert">{error}</p>
{:else if notice}
  <p class="notice" role="status">{notice}</p>
{/if}
