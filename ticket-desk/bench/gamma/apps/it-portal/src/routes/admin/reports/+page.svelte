<script lang="ts">
  import { enhance } from "$app/forms";
  import { FormMessage, formatDateTime } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();
</script>

<svelte:head><title>Scheduled reports</title></svelte:head>

<div class="stack">
  <h1>Scheduled reports</h1>
  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  <table>
    <thead><tr><th>Report</th><th>Schedule</th><th>Recipients</th><th>Last run</th><th></th></tr></thead>
    <tbody>
      {#each data.reports as report (report.id)}
        <tr>
          <td>{report.kind}</td>
          <td><code>{report.cron}</code></td>
          <td>{report.recipients.join(", ")}</td>
          <td>{report.lastRunAt ? formatDateTime(report.lastRunAt) : "never"}</td>
          <td>
            <form method="POST" action="?/remove" use:enhance>
              <input type="hidden" name="id" value={report.id} />
              <button class="btn btn-danger" type="submit">Remove</button>
            </form>
          </td>
        </tr>
      {:else}
        <tr><td class="muted" colspan="5">No schedules yet.</td></tr>
      {/each}
    </tbody>
  </table>

  <form method="POST" action="?/create" use:enhance class="card stack">
    <h2>Schedule a report</h2>
    <div class="inline-form">
      <select name="kind" aria-label="Report">
        {#each data.kinds as kind (kind)}<option value={kind}>{kind}</option>{/each}
      </select>
      <input name="cron" placeholder="0 8 * * 1" aria-label="Schedule" required />
      <input name="recipients" placeholder="Recipients" aria-label="Recipients" />
      <button class="btn btn-primary" type="submit">Schedule</button>
    </div>
  </form>

  <form method="POST" action="?/run" use:enhance class="card stack">
    <h2>Send one now</h2>
    <div class="inline-form">
      <select name="kind" aria-label="Report">
        {#each data.kinds as kind (kind)}<option value={kind}>{kind}</option>{/each}
      </select>
      <input name="recipients" placeholder="Recipients" aria-label="Recipients" />
      <button class="btn" type="submit">Run</button>
    </div>
  </form>
</div>
