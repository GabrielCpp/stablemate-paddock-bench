<script lang="ts">
  let {
    label,
    value = $bindable(""),
    type = "text",
    name,
    placeholder,
    required = false,
    error,
  }: {
    label: string;
    value?: string;
    type?: string;
    name?: string;
    placeholder?: string;
    required?: boolean;
    error?: string;
  } = $props();
  const id = $props.id();
</script>

<div class="field">
  <label class="field-label" for={id}>{label}</label>
  <input {id} {type} {name} {placeholder} {required} bind:value aria-invalid={error ? true : undefined} />
  {#if error}
    <span class="field-error" role="alert">{error}</span>
  {/if}
</div>
