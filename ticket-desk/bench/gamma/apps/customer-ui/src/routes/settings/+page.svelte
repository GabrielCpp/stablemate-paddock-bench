<script lang="ts">
  import { untrack } from "svelte";
  import { enhance } from "$app/forms";
  import { CheckboxField, FormMessage, TextField } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();
  let locale = $state(untrack(() => data.locale));
  let timeZone = $state(untrack(() => data.timeZone));
</script>

<svelte:head><title>Settings</title></svelte:head>

<div class="stack">
  <h1>Notification settings</h1>

  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  <form method="POST" action="?/save" use:enhance class="stack">
    <div class="grid-2">
      <TextField label="Language" name="locale" bind:value={locale} />
      <TextField label="Time zone" name="timeZone" bind:value={timeZone} />
    </div>
    <table>
      <thead>
        <tr><th>Tell me about</th><th>Push</th><th>Text</th><th>Inbox</th></tr>
      </thead>
      <tbody>
        {#each data.kinds as item (item.kind)}
          <tr>
            <td>{item.label}</td>
            <td><CheckboxField label="Push" name={`push:${item.kind}`} checked={item.push} /></td>
            <td><CheckboxField label="Text" name={`sms:${item.kind}`} checked={item.sms} /></td>
            <td><CheckboxField label="Inbox" name={`inApp:${item.kind}`} checked={item.inApp} /></td>
          </tr>
        {/each}
      </tbody>
    </table>
    <div><button class="btn btn-primary" type="submit">Save</button></div>
  </form>
</div>
