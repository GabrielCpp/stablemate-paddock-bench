<script lang="ts">
  import { enhance } from "$app/forms";
  import { env } from "$env/dynamic/public";
  import {
    AttachmentList,
    CommentThread,
    FormMessage,
    Markdown,
    PriorityChip,
    SlaCountdown,
    SlaCountdownTimer,
    StatusBadge,
    TextAreaField,
    UploadField,
    acceptsComments,
    canReopen,
    categoryLabels,
    formatDateTime,
  } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();

  let body = $state("");
  let attachmentIds = $state<string[]>([]);
  const ticket = $derived(data.ticket);
  const response = $derived(data.timers?.response);
  const resolution = $derived(data.timers?.resolution);
</script>

<svelte:head><title>{ticket.title}</title></svelte:head>

<div class="stack">
  <p><a href="/tickets">All tickets</a></p>
  <div class="row">
    <h1>{ticket.title}</h1>
    <StatusBadge status={ticket.status} />
    <PriorityChip priority={ticket.priority} />
  </div>

  <div class="strip">
    <span>{ticket.id}</span>
    <span>{categoryLabels[ticket.category]}</span>
    <span>Opened {formatDateTime(ticket.createdAt)}</span>
    <span>Assigned to {data.assignee?.name || "nobody yet"}</span>
  </div>

  <div class="strip" data-testid="sla">
    <SlaCountdown
      label="First response"
      due={response?.due ?? ticket.sla?.responseDue}
      breached={response?.breached ?? ticket.sla?.responseBreached}
      stopped={response?.stopped}
      paused={data.timers?.paused ?? ticket.sla?.paused}
    />
    {#if env.PUBLIC_SHOW_SLA_COUNTDOWN === "true"}
      <SlaCountdownTimer label="Resolution" due_at={resolution?.due ?? ticket.sla?.resolutionDue} />
    {:else}
      <SlaCountdown
        label="Resolution"
        due={resolution?.due ?? ticket.sla?.resolutionDue}
        breached={resolution?.breached ?? ticket.sla?.resolutionBreached}
        stopped={resolution?.stopped}
        paused={data.timers?.paused ?? ticket.sla?.paused}
      />
    {/if}
  </div>

  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  <section class="card"><Markdown source={ticket.description} /></section>

  {#if data.attachments.length}
    <section class="stack">
      <h2>Attachments</h2>
      <AttachmentList attachments={data.attachments} urls={data.urls} />
    </section>
  {/if}

  <section class="stack">
    <h2>Conversation</h2>
    <CommentThread
      comments={data.comments}
      authorName={(id) => data.names[id] ?? id}
      currentUserId={data.user.sub}
    />
  </section>

  {#if canReopen(ticket.status)}
    <form method="POST" action="?/reopen" use:enhance>
      <button class="btn" type="submit">Reopen this ticket</button>
    </form>
  {/if}

  {#if acceptsComments(ticket.status)}
    <form
      method="POST"
      action="?/comment"
      class="stack"
      use:enhance={() => async ({ update }) => {
        await update();
        body = "";
        attachmentIds = [];
      }}
    >
      <TextAreaField label="Reply" name="body" bind:value={body} required />
      {#key data.comments.length}
        <UploadField ownerKind="ticket" ownerId={ticket.id} bind:ids={attachmentIds} />
      {/key}
      <button class="btn btn-primary" type="submit">Send reply</button>
    </form>
  {/if}
</div>
