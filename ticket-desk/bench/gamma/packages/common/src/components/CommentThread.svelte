<script lang="ts">
  import type { Comment } from "@gamma/protobuf/ticket";
  import { formatDateTime } from "../format";

  let {
    comments,
    authorName = (id: string) => id,
    currentUserId,
  }: {
    comments: readonly Comment[];
    authorName?: (authorId: string) => string;
    currentUserId?: string;
  } = $props();
</script>

{#if comments.length === 0}
  <p class="muted">No comments yet.</p>
{:else}
  <ul class="comment-thread">
    {#each comments as comment (comment.id)}
      <li class="comment" class:comment-own={comment.authorId === currentUserId} class:comment-internal={comment.internal}>
        <div class="comment-head">
          <strong>{authorName(comment.authorId)}</strong>
          <span class="muted">{formatDateTime(comment.createdAt)}</span>
          {#if comment.internal}
            <span class="chip chip-warning">Internal</span>
          {/if}
        </div>
        <p class="comment-body">{comment.body}</p>
      </li>
    {/each}
  </ul>
{/if}
