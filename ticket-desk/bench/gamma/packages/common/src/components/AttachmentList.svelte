<script lang="ts">
  import { ScanStatus, type Attachment } from "@gamma/protobuf/attachment";
  import { scanLabels } from "../domain";
  import { formatSize } from "../format";

  let {
    attachments,
    urls = {},
  }: {
    attachments: readonly Attachment[];
    urls?: Readonly<Record<string, string>>;
  } = $props();
</script>

{#if attachments.length === 0}
  <p class="muted">No attachments.</p>
{:else}
  <ul class="attachment-list">
    {#each attachments as attachment (attachment.id)}
      <li>
        {#if urls[attachment.id]}
          <a href={urls[attachment.id]} download={attachment.fileName}>{attachment.fileName}</a>
        {:else}
          <span>{attachment.fileName}</span>
        {/if}
        <span class="muted">{formatSize(attachment.size)}</span>
        <span
          class="chip chip-{attachment.scanStatus === ScanStatus.CLEAN ? 'success' : attachment.scanStatus === ScanStatus.BLOCKED ? 'danger' : 'muted'}"
          >{scanLabels[attachment.scanStatus]}</span
        >
      </li>
    {/each}
  </ul>
{/if}
