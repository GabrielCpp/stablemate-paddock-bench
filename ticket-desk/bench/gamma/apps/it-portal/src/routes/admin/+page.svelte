<script lang="ts">
  import { enhance } from "$app/forms";
  import { FormMessage, roleLabels } from "@gamma/common";
  import { UserRole } from "@gamma/protobuf/user";
  import type { PageProps } from "./$types";

  let { data, form }: PageProps = $props();

  const roles = [UserRole.CUSTOMER, UserRole.AGENT, UserRole.ADMIN];
</script>

<svelte:head><title>Users and roles</title></svelte:head>

<div class="stack">
  <h1>Users and roles</h1>
  <FormMessage
    error={form && "error" in form ? String(form.error) : null}
    notice={form && "notice" in form ? String(form.notice) : null}
  />
  <table>
    <thead><tr><th>Name</th><th>Email</th><th>Team</th><th>Role</th></tr></thead>
    <tbody>
      {#each data.users as person (person.sub)}
        <tr>
          <td>{person.name}</td>
          <td>{person.email}</td>
          <td>{data.teamNames[person.teamId] ?? ""}</td>
          <td>
            <form method="POST" action="?/setRole" use:enhance class="inline-form">
              <input type="hidden" name="sub" value={person.sub} />
              <select name="role" aria-label={`Role of ${person.name}`}>
                {#each roles as role (role)}
                  <option value={role} selected={person.role === role}>{roleLabels[role]}</option>
                {/each}
              </select>
              <button class="btn" type="submit">Save</button>
            </form>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>
