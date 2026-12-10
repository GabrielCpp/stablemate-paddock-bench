<script lang="ts" generics="V extends string | number">
  let {
    label,
    value = $bindable(),
    options,
    name,
    disabled = false,
  }: {
    label: string;
    value?: V;
    options: readonly { value: V; label: string }[];
    name?: string;
    disabled?: boolean;
  } = $props();
  const id = $props.id();
</script>

<div class="field">
  <label class="field-label" for={id}>{label}</label>
  <select {id} {name} {disabled} bind:value>
    {#each options as option (option.value)}
      <option value={option.value}>{option.label}</option>
    {/each}
  </select>
</div>
