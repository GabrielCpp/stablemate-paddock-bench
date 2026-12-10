<script lang="ts">
  import { formatDuration } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data }: PageProps = $props();

  function percent(met: number, breached: number): string {
    const total = met + breached;
    return total === 0 ? "none due" : `${Math.round((met / total) * 100)}%`;
  }

  const groups = $derived([
    { title: "By status", counts: data.queue.byStatus },
    { title: "By category", counts: data.queue.byCategory },
    { title: "By priority", counts: data.queue.byPriority },
    { title: "By team", counts: data.queue.byTeam },
  ]);
</script>

<svelte:head><title>Reports</title></svelte:head>

<div class="stack">
  <h1>Reports</h1>

  <form method="GET" class="inline-form">
    <label class="field-label" for="from">From</label>
    <input id="from" type="date" name="from" value={data.from} />
    <label class="field-label" for="to">To</label>
    <input id="to" type="date" name="to" value={data.to} />
    <button class="btn btn-primary" type="submit">Run</button>
  </form>

  <section class="stack">
    <h2>Queue</h2>
    <p>{data.queue.total} tickets in the period.</p>
    <div class="grid-cards">
      {#each groups as group (group.title)}
        <div class="card">
          <h3>{group.title}</h3>
          <table>
            <tbody>
              {#each Object.entries(group.counts) as [key, count] (key)}
                <tr><td>{data.teamNames[key] ?? key}</td><td>{count}</td></tr>
              {:else}
                <tr><td class="muted">Nothing</td></tr>
              {/each}
            </tbody>
          </table>
        </div>
      {/each}
    </div>
  </section>

  <section class="stack">
    <h2>Workload</h2>
    <table>
      <thead><tr><th>Agent</th><th>Open</th><th>In progress</th><th>Median age</th></tr></thead>
      <tbody>
        {#each data.workload as agent (agent.agentId)}
          <tr>
            <td>{agent.agentName || agent.agentId}</td>
            <td>{agent.open}</td>
            <td>{agent.inProgress}</td>
            <td>{formatDuration(Math.floor(Number(agent.medianAgeSeconds) / 60))}</td>
          </tr>
        {:else}
          <tr><td class="muted" colspan="4">Nobody has open work.</td></tr>
        {/each}
      </tbody>
    </table>
  </section>

  <section class="stack">
    <h2>SLA attainment</h2>
    <table>
      <thead>
        <tr><th>Team</th><th>First response</th><th>Resolution</th><th>Avg response</th><th>Avg resolution</th></tr>
      </thead>
      <tbody>
        {#each data.sla as team (team.teamId)}
          <tr>
            <td>{data.teamNames[team.teamId] ?? team.teamId}</td>
            <td>{percent(team.responseMet, team.responseBreached)}</td>
            <td>{percent(team.resolutionMet, team.resolutionBreached)}</td>
            <td>{formatDuration(Math.round(team.avgResponseMinutes))}</td>
            <td>{formatDuration(Math.round(team.avgResolutionMinutes))}</td>
          </tr>
        {:else}
          <tr><td class="muted" colspan="5">No deadlines fell in the period.</td></tr>
        {/each}
      </tbody>
    </table>
  </section>
</div>
