<script lang="ts">
  import { enhance } from "$app/forms";
  import { FormMessage } from "@gamma/common";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();
</script>

<svelte:head><title>Teams</title></svelte:head>

<div class="stack">
  <h1>Teams</h1>
  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />

  {#each data.teams as team (team.id)}
    <form method="POST" action="?/update" use:enhance class="card stack">
      <input type="hidden" name="teamId" value={team.id} />
      <div class="inline-form">
        <input name="name" value={team.name} aria-label="Team name" />
        <select name="leadId" aria-label="Team lead">
          <option value="">No lead</option>
          {#each data.staff as person (person.sub)}
            <option value={person.sub} selected={team.leadId === person.sub}>{person.name}</option>
          {/each}
        </select>
      </div>
      <fieldset>
        <legend>Members</legend>
        {#each data.staff as person (person.sub)}
          <label class="check">
            <input type="checkbox" name="memberId" value={person.sub} checked={team.memberIds.includes(person.sub)} />
            <span>{person.name}</span>
          </label>
        {/each}
      </fieldset>
      <div><button class="btn btn-primary" type="submit">Save team</button></div>
    </form>
  {/each}

  <form method="POST" action="?/create" use:enhance class="card stack">
    <h2>New team</h2>
    <div class="inline-form">
      <input name="name" placeholder="Name" aria-label="Team name" />
      <select name="leadId" aria-label="Team lead">
        <option value="">No lead</option>
        {#each data.staff as person (person.sub)}
          <option value={person.sub}>{person.name}</option>
        {/each}
      </select>
    </div>
    <fieldset>
      <legend>Members</legend>
      {#each data.staff as person (person.sub)}
        <label class="check">
          <input type="checkbox" name="memberId" value={person.sub} />
          <span>{person.name}</span>
        </label>
      {/each}
    </fieldset>
    <div><button class="btn btn-primary" type="submit">Create team</button></div>
  </form>
</div>
