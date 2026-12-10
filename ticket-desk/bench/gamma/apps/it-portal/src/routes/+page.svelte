<script lang="ts">
  import { enhance } from "$app/forms";
  import {
    DataTable,
    FormMessage,
    PriorityChip,
    SlaCountdown,
    StatusBadge,
    categoryLabels,
    formatAge,
    formatDuration,
    priorityLabels,
    statusLabels,
    ticketCategories,
    ticketPriorities,
    ticketStatuses,
  } from "@gamma/common";
  import { TicketSort, TicketStatus, type Ticket } from "@gamma/protobuf/ticket";
  import { page } from "$app/state";
  import { onMount } from "svelte";
  import { addView, readViews, removeView, writeViews, type SavedView } from "$lib/views";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();

  const columns = [
    { key: "id", label: "Ticket", text: (row: Ticket) => row.id },
    { key: "title", label: "Title", text: (row: Ticket) => row.title, cell: title },
    { key: "status", label: "Status", text: (row: Ticket) => statusLabels[row.status], cell: status },
    { key: "priority", label: "Priority", text: (row: Ticket) => priorityLabels[row.priority], cell: priority },
    { key: "sla", label: "SLA", text: () => "", cell: sla },
    { key: "assignee", label: "Assignee", text: (row: Ticket) => data.names[row.assigneeId] ?? "", cell: assignee },
    { key: "age", label: "Age", text: (row: Ticket) => formatAge(row.createdAt) },
  ];

  const sortOptions = [
    { value: TicketSort.UPDATED, label: "Last updated" },
    { value: TicketSort.CREATED, label: "Created" },
    { value: TicketSort.PRIORITY, label: "Priority" },
    { value: TicketSort.SLA_DUE, label: "SLA due" },
  ];

  let views = $state<SavedView[]>([]);
  let viewName = $state("");

  onMount(() => {
    views = readViews(localStorage);
  });

  function saveView(event: SubmitEvent) {
    event.preventDefault();
    const name = viewName.trim();
    if (!name) {
      return;
    }
    views = addView(views, { name, query: currentQuery });
    writeViews(localStorage, views);
    viewName = "";
  }

  function deleteView(name: string) {
    views = removeView(views, name);
    writeViews(localStorage, views);
  }

  const currentQuery = $derived(page.url.searchParams.toString());
</script>

{#snippet title(row: Ticket)}
  <a href={`/tickets/${row.id}`}>{row.title}</a>
{/snippet}
{#snippet status(row: Ticket)}
  <StatusBadge status={row.status} />
{/snippet}
{#snippet priority(row: Ticket)}
  <PriorityChip priority={row.priority} />
{/snippet}
{#snippet sla(row: Ticket)}
  <SlaCountdown
    due={row.sla?.resolutionDue}
    breached={row.sla?.resolutionBreached}
    paused={row.sla?.paused}
    stopped={row.status >= TicketStatus.RESOLVED}
  />
{/snippet}
{#snippet assignee(row: Ticket)}
  {#if row.assigneeId}
    {data.names[row.assigneeId] ?? row.assigneeId}
  {:else}
    <form method="POST" action="?/assignSelf" use:enhance>
      <input type="hidden" name="ticketId" value={row.id} />
      <button class="btn" type="submit">Take it</button>
    </form>
  {/if}
{/snippet}

<svelte:head><title>Queue</title></svelte:head>

<div class="stack">
  <h1>Queue</h1>

  {#if data.summary}
    <div class="strip" data-testid="summary">
      <span>{data.summary.total} tickets</span>
      <span>Oldest open {formatDuration(Math.floor(Number(data.summary.oldestOpenAgeSeconds) / 60))}</span>
    </div>
  {/if}

  {#if data.atRisk.length}
    <div class="strip" data-testid="at-risk">
      <strong>At risk</strong>
      {#each data.atRisk as item (`${item.sla?.ticketId}-${item.timer}`)}
        <a href={`/tickets/${item.sla?.ticketId}`} class="chip chip-warning">
          {item.sla?.ticketId} {item.timer}
          {item.remainingMinutes < 0n ? "overdue" : `${formatDuration(Number(item.remainingMinutes))} left`}
        </a>
      {/each}
    </div>
  {/if}

  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  <form method="GET" class="inline-form" aria-label="Filters">
    <input type="search" name="q" value={data.filter.query} placeholder="Search tickets" aria-label="Search tickets" />
    <select name="status" multiple size="3" aria-label="Status">
      {#each ticketStatuses as value (value)}
        <option {value} selected={data.filter.statuses.includes(value)}>{statusLabels[value]}</option>
      {/each}
    </select>
    <select name="category" aria-label="Category">
      <option value="">Any category</option>
      {#each ticketCategories as value (value)}
        <option {value} selected={data.filter.category === value}>{categoryLabels[value]}</option>
      {/each}
    </select>
    <select name="priority" aria-label="Priority">
      <option value="">Any priority</option>
      {#each ticketPriorities as value (value)}
        <option {value} selected={data.filter.priority === value}>{priorityLabels[value]}</option>
      {/each}
    </select>
    <select name="assignee" aria-label="Assignee">
      <option value="">Anyone</option>
      <option value="me" selected={data.filter.assignee === "me"}>Me</option>
      <option value="none" selected={data.filter.assignee === "none"}>Unassigned</option>
    </select>
    <select name="sort" aria-label="Sort by">
      {#each sortOptions as option (option.value)}
        <option value={option.value} selected={data.filter.sort === option.value}>{option.label}</option>
      {/each}
    </select>
    <select name="order" aria-label="Order">
      <option value="desc" selected={data.filter.descending}>Newest first</option>
      <option value="asc" selected={!data.filter.descending}>Oldest first</option>
    </select>
    <button class="btn btn-primary" type="submit">Apply</button>
    <a class="btn" href="/">Clear</a>
  </form>

  <div class="row-tight">
    <strong>Saved views</strong>
    {#each views as view (view.name)}
      <span class="chip chip-neutral">
        <a href={`/?${view.query}`}>{view.name}</a>
        <button class="btn" type="button" aria-label={`Remove ${view.name}`} onclick={() => deleteView(view.name)}>x</button>
      </span>
    {:else}
      <span class="muted">None yet.</span>
    {/each}
    <form class="inline-form" onsubmit={saveView}>
      <input bind:value={viewName} placeholder="Name this view" aria-label="View name" />
      <button class="btn" type="submit">Save view</button>
    </form>
  </div>

  <DataTable {columns} rows={data.tickets} rowKey={(row) => row.id} empty="The queue is empty." />
</div>
