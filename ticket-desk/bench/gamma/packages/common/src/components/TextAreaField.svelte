<script lang="ts">
  let {
    label,
    value = $bindable(""),
    name,
    placeholder,
    required = false,
    rows = 4,
    error,
  }: {
    label: string;
    value?: string;
    name?: string;
    placeholder?: string;
    required?: boolean;
    rows?: number;
    error?: string;
  } = $props();
  const id = $props.id();
</script>

<div class="field">
  <label class="field-label" for={id}>{label}</label>
  <textarea {id} {name} {placeholder} {required} {rows} bind:value aria-invalid={error ? true : undefined}></textarea>
  {#if error}
    <span class="field-error" role="alert">{error}</span>
  {/if}
</div>
