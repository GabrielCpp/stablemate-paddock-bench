<script lang="ts" generics="T">
  import type { Snippet } from "svelte";

  interface Column<R> {
    key: string;
    label: string;
    text: (row: R) => string;
    cell?: Snippet<[R]>;
  }

  let {
    columns,
    rows,
    rowKey,
    filterable = true,
    empty = "Nothing to show.",
    toolbar,
  }: {
    columns: readonly Column<T>[];
    rows: readonly T[];
    rowKey: (row: T) => string;
    filterable?: boolean;
    empty?: string;
    toolbar?: Snippet;
  } = $props();

  let filter = $state("");

  const visible = $derived(
    filter.trim() === ""
      ? rows
      : rows.filter((row) =>
          columns.some((column) => column.text(row).toLowerCase().includes(filter.trim().toLowerCase())),
        ),
  );
</script>

<div class="stack">
  {#if filterable || toolbar}
    <div class="row">
      {#if filterable}
        <label class="field">
          <span class="field-label">Filter this page</span>
          <input type="search" bind:value={filter} placeholder="Type to filter" />
        </label>
      {/if}
      {@render toolbar?.()}
    </div>
  {/if}
  {#if visible.length === 0}
    <p class="muted">{empty}</p>
  {:else}
    <table class="data">
      <thead>
        <tr>
          {#each columns as column (column.key)}
            <th>{column.label}</th>
          {/each}
        </tr>
      </thead>
      <tbody>
        {#each visible as row (rowKey(row))}
          <tr>
            {#each columns as column (column.key)}
              <td>
                {#if column.cell}
                  {@render column.cell(row)}
                {:else}
                  {column.text(row)}
                {/if}
              </td>
            {/each}
          </tr>
        {/each}
      </tbody>
    </table>
  {/if}
</div>
