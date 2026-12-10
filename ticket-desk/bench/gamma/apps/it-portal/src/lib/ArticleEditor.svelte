<script lang="ts">
  import { enhance } from "$app/forms";
  import { Markdown, SelectField, TextAreaField, TextField, articleCategories } from "@gamma/common";
  import { untrack } from "svelte";

  let {
    action,
    title: initialTitle = "",
    body: initialBody = "",
    category: initialCategory = "software",
    tags: initialTags = [],
    submit = "Save",
  }: {
    action: string;
    title?: string;
    body?: string;
    category?: string;
    tags?: readonly string[];
    submit?: string;
  } = $props();

  let title = $state(untrack(() => initialTitle));
  let body = $state(untrack(() => initialBody));
  let category = $state(untrack(() => initialCategory));
  let tags = $state(untrack(() => initialTags.join(", ")));

  const categoryOptions = articleCategories.map((value) => ({ value, label: value }));
</script>

<form method="POST" {action} use:enhance class="stack">
  <TextField label="Title" name="title" bind:value={title} required />
  <div class="grid-2">
    <SelectField label="Category" name="category" bind:value={category} options={categoryOptions} />
    <TextField label="Tags" name="tags" bind:value={tags} placeholder="comma separated" />
  </div>
  <div class="grid-2">
    <TextAreaField label="Body (Markdown)" name="body" bind:value={body} rows={16} required />
    <div class="stack" data-testid="preview">
      <span class="field-label">Preview</span>
      <div class="card"><Markdown source={body} /></div>
    </div>
  </div>
  <div><button class="btn btn-primary" type="submit">{submit}</button></div>
</form>
