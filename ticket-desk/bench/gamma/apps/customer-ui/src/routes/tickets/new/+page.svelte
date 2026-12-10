<script lang="ts">
  import { untrack } from "svelte";
  import { enhance } from "$app/forms";
  import {
    FormMessage,
    SelectField,
    TextAreaField,
    TextField,
    UploadField,
    assetKindLabels,
    categoryLabels,
    customerPriorities,
    priorityLabels,
    ticketCategories,
  } from "@gamma/common";
  import { TicketPriority } from "@gamma/protobuf/ticket";
  import type { SubmitFunction } from "@sveltejs/kit";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();

  let title = $state("");
  let description = $state("");
  let category = $state(untrack(() => data.category));
  let priority = $state(TicketPriority.NORMAL);
  let assetId = $state(untrack(() => data.assetId));
  let attachmentIds = $state<string[]>([]);
  let suggestions = $state<{ id: string; title: string }[]>([]);
  let suggestForm: HTMLFormElement | undefined;
  let timer: ReturnType<typeof setTimeout> | undefined;

  $effect(() => {
    void title;
    void category;
    timer = setTimeout(() => suggestForm?.requestSubmit(), 400);
    return () => clearTimeout(timer);
  });

  const collect: SubmitFunction = () => async ({ result }) => {
    if (result.type === "success" && result.data && Array.isArray(result.data.suggestions)) {
      suggestions = result.data.suggestions as { id: string; title: string }[];
    }
  };

  const categoryOptions = ticketCategories.map((value) => ({ value, label: categoryLabels[value] }));
  const priorityOptions = customerPriorities.map((value) => ({ value, label: priorityLabels[value] }));
  const assetOptions = $derived([
    { value: "", label: "No device" },
    ...data.assets.map((item) => ({
      value: item.id,
      label: `${assetKindLabels[item.kind]} ${item.model} (${item.tag})`,
    })),
  ]);
</script>

<svelte:head><title>New ticket</title></svelte:head>

<div class="stack">
  <h1>Open a ticket</h1>

  <form method="POST" action="?/suggest" use:enhance={collect} bind:this={suggestForm} hidden>
    <input name="title" value={title} />
    <input name="category" value={category} />
  </form>

  <form method="POST" action="?/create" use:enhance class="stack">
    <FormMessage error={form && "error" in form ? String(form.error) : null} />
    <TextField label="Title" name="title" bind:value={title} required placeholder="What is wrong?" />
    <TextAreaField label="Description" name="description" bind:value={description} rows={6} />
    <div class="grid-2">
      <SelectField label="Category" name="category" bind:value={category} options={categoryOptions} />
      <SelectField label="Priority" name="priority" bind:value={priority} options={priorityOptions} />
    </div>
    <SelectField label="Device" name="assetId" bind:value={assetId} options={assetOptions} />
    <UploadField ownerKind="draft" ownerId={data.user.sub} bind:ids={attachmentIds} />

    {#if suggestions.length}
      <div class="notice" data-testid="suggestions">
        <strong>These articles may already help</strong>
        <ul>
          {#each suggestions as item (item.id)}
            <li><a href={`/help/${item.id}`} target="_blank" rel="noreferrer">{item.title}</a></li>
          {/each}
        </ul>
      </div>
    {/if}

    <div class="row">
      <button class="btn btn-primary" type="submit">Open ticket</button>
      <a class="btn" href="/tickets">Cancel</a>
    </div>
  </form>
</div>
