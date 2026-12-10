<script lang="ts">
  import { enhance } from "$app/forms";
  import { FormMessage, formatDuration } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();
</script>

<svelte:head><title>SLA policies</title></svelte:head>

<div class="stack">
  <h1>SLA policies</h1>
  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  <table>
    <thead>
      <tr><th>Category</th><th>Priority</th><th>First response</th><th>Resolution</th><th>Escalation</th><th></th></tr>
    </thead>
    <tbody>
      {#each data.policies as policy (`${policy.category}-${policy.priority}`)}
        <tr>
          <td>{policy.category}</td>
          <td>{policy.priority}</td>
          <td>{formatDuration(policy.firstResponseMinutes)}</td>
          <td>{formatDuration(policy.resolutionMinutes)}</td>
          <td>
            {policy.notifyTeamLead ? "tell the lead" : ""}
            {policy.raisePriority ? "raise priority" : ""}
          </td>
          <td>
            <form method="POST" action="?/remove" use:enhance>
              <input type="hidden" name="category" value={policy.category} />
              <input type="hidden" name="priority" value={policy.priority} />
              <button class="btn btn-danger" type="submit">Remove</button>
            </form>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>

  <form method="POST" action="?/save" use:enhance class="card stack">
    <h2>Add or change a policy</h2>
    <div class="grid-2">
      <div class="field">
        <label class="field-label" for="sla-category">Category</label>
        <select id="sla-category" name="category">
          {#each data.categories as item (item)}<option value={item}>{item}</option>{/each}
        </select>
      </div>
      <div class="field">
        <label class="field-label" for="sla-priority">Priority</label>
        <select id="sla-priority" name="priority">
          {#each data.priorities as item (item)}<option value={item}>{item}</option>{/each}
        </select>
      </div>
      <div class="field">
        <label class="field-label" for="sla-first">First response (minutes)</label>
        <input id="sla-first" name="firstResponseMinutes" type="number" min="1" required />
      </div>
      <div class="field">
        <label class="field-label" for="sla-resolution">Resolution (minutes)</label>
        <input id="sla-resolution" name="resolutionMinutes" type="number" min="1" required />
      </div>
    </div>
    <label class="check"><input type="checkbox" name="notifyTeamLead" /><span>Tell the team lead on a breach</span></label>
    <label class="check"><input type="checkbox" name="raisePriority" /><span>Raise the priority on a breach</span></label>
    <div><button class="btn btn-primary" type="submit">Save policy</button></div>
  </form>
</div>
