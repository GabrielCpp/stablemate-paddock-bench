<script lang="ts">
  import { enhance } from "$app/forms";
  import { env } from "$env/dynamic/public";
  import {
    AssetCard,
    ArticleCard,
    AttachmentList,
    CommentThread,
    FormMessage,
    Markdown,
    PriorityChip,
    SelectField,
    SlaCountdown,
    SlaCountdownTimer,
    StatusBadge,
    TextAreaField,
    UploadField,
    acceptsComments,
    categoryLabels,
    formatDateTime,
    isTerminal,
    nextStatuses,
    statusLabels,
  } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();

  let body = $state("");
  let visibility = $state("public");
  let attachmentIds = $state<string[]>([]);
  let mention = $state("");
  let toStatus = $state(0);
  let assigneeId = $state("");

  const ticket = $derived(data.ticket);
  const response = $derived(data.timers?.response);
  const resolution = $derived(data.timers?.resolution);
  const transitions = $derived(nextStatuses(ticket.status));
  const statusOptions = $derived([
    { value: 0, label: "Choose" },
    ...transitions.map((value) => ({ value, label: statusLabels[value] })),
  ]);
  const agentOptions = $derived([
    { value: "", label: "Choose an agent" },
    ...data.agents.map((agent) => ({ value: agent.sub, label: agent.name || agent.email })),
  ]);
  const mentionOptions = $derived([
    { value: "", label: "Mention someone" },
    ...data.agents.map((agent) => ({ value: agent.email.split("@")[0], label: agent.name || agent.email })),
  ]);

  $effect(() => {
    if (mention) {
      body = `${body}${body && !body.endsWith(" ") ? " " : ""}@${mention} `;
      mention = "";
    }
  });
</script>

<svelte:head><title>{ticket.title}</title></svelte:head>

<div class="stack">
  <p><a href="/">Queue</a></p>
  <div class="row">
    <h1>{ticket.title}</h1>
    <StatusBadge status={ticket.status} />
    <PriorityChip priority={ticket.priority} />
  </div>

  <div class="strip">
    <span>{ticket.id}</span>
    <span>{categoryLabels[ticket.category]}</span>
    <span>Opened {formatDateTime(ticket.createdAt)}</span>
    <span>Customer {data.customer?.name || ticket.customerId}</span>
    <span>Assignee {data.assignee?.name || "nobody"}</span>
    {#if data.user.role === "admin"}
      <a href={`/admin/audit?objectKind=ticket&objectId=${ticket.id}`}>Audit log</a>
    {/if}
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

  {#if !isTerminal(ticket.status)}
    <section class="card stack">
      <h2>Work the ticket</h2>
      <div class="row-tight">
        <form method="POST" action="?/assignSelf" use:enhance>
          <button class="btn btn-primary" type="submit">Assign to me</button>
        </form>
        <form method="POST" action="?/assign" use:enhance class="inline-form">
          <SelectField label="Assign to" name="assigneeId" bind:value={assigneeId} options={agentOptions} />
          <button class="btn" type="submit">Assign</button>
        </form>
      </div>
      {#if transitions.length}
        <form method="POST" action="?/transition" use:enhance class="inline-form">
          <SelectField label="Move to" name="toStatus" bind:value={toStatus} options={statusOptions} />
          <input name="comment" placeholder="Note for the history" aria-label="Note for the history" />
          <button class="btn" type="submit">Move</button>
        </form>
      {/if}
      <form method="POST" action="?/cancel" use:enhance class="inline-form">
        <input name="reason" placeholder="Reason" aria-label="Reason to cancel" />
        <button class="btn btn-danger" type="submit">Cancel ticket</button>
      </form>
    </section>
  {/if}

  <section class="stack">
    <h2>Devices</h2>
    <div class="grid-cards">
      {#each data.linkedAssets as asset (asset.id)}
        <div class="card stack">
          <AssetCard {asset} href={`/assets/${asset.id}`} />
          <form method="POST" action="?/unlinkAsset" use:enhance>
            <input type="hidden" name="assetId" value={asset.id} />
            <button class="btn" type="submit">Unlink</button>
          </form>
        </div>
      {:else}
        <p class="muted">No device linked.</p>
      {/each}
    </div>
    <form method="POST" action="?/linkAsset" use:enhance class="inline-form">
      <label class="field-label" for="link-asset">Link a device</label>
      <select id="link-asset" name="assetId">
        <option value="">Choose</option>
        {#each data.assetChoices as asset (asset.id)}
          <option value={asset.id}>{asset.tag} {asset.model}</option>
        {/each}
      </select>
      <button class="btn" type="submit">Link</button>
    </form>
  </section>

  <section class="stack">
    <h2>Articles</h2>
    <div class="grid-cards">
      {#each data.linkedArticles as article (article.id)}
        <ArticleCard {article} href={`/knowledge/${article.id}`} />
      {:else}
        <p class="muted">No article linked.</p>
      {/each}
    </div>
    <form method="POST" action="?/linkArticle" use:enhance class="inline-form">
      <label class="field-label" for="link-article">Link an article</label>
      <select id="link-article" name="articleId">
        <option value="">Choose</option>
        {#each data.articleChoices as article (article.id)}
          <option value={article.id}>{article.title}</option>
        {/each}
      </select>
      <button class="btn" type="submit">Link</button>
    </form>
  </section>

  <section class="stack">
    <h2>Watchers</h2>
    <ul>
      {#each data.watchers as watcher (watcher.sub)}
        <li>
          {watcher.name || watcher.sub}
          <form method="POST" action="?/removeWatcher" use:enhance class="inline-form">
            <input type="hidden" name="userId" value={watcher.sub} />
            <button class="btn" type="submit">Remove</button>
          </form>
        </li>
      {:else}
        <li class="muted">Nobody is watching.</li>
      {/each}
    </ul>
    <form method="POST" action="?/addWatcher" use:enhance class="inline-form">
      <label class="field-label" for="watch-user">Add a watcher</label>
      <select id="watch-user" name="userId">
        <option value="">Choose</option>
        {#each data.agents as agent (agent.sub)}
          <option value={agent.sub}>{agent.name || agent.email}</option>
        {/each}
      </select>
      <button class="btn" type="submit">Watch</button>
    </form>
  </section>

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
      <TextAreaField label="Comment" name="body" bind:value={body} required />
      <div class="inline-form">
        <SelectField label="Mention" bind:value={mention} options={mentionOptions} />
        <label class="check">
          <input type="radio" name="visibility" value="public" bind:group={visibility} />
          <span>Public</span>
        </label>
        <label class="check">
          <input type="radio" name="visibility" value="internal" bind:group={visibility} />
          <span>Internal</span>
        </label>
      </div>
      {#key data.comments.length}
        <UploadField ownerKind="ticket" ownerId={ticket.id} bind:ids={attachmentIds} />
      {/key}
      <button class="btn btn-primary" type="submit">Add comment</button>
    </form>
  {/if}

  <section class="stack">
    <h2>History</h2>
    <table>
      <thead><tr><th>When</th><th>Who</th><th>Field</th><th>From</th><th>To</th></tr></thead>
      <tbody>
        {#each data.history as entry (entry.id)}
          <tr>
            <td>{formatDateTime(entry.at)}</td>
            <td>{data.names[entry.actorId] ?? entry.actorId}</td>
            <td>{entry.field}</td>
            <td>{entry.from}</td>
            <td>{entry.to}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </section>
</div>
