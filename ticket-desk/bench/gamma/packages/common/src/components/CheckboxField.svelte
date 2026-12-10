<script lang="ts">
  let {
    label,
    checked = $bindable(false),
    name,
    value = "on",
    disabled = false,
  }: {
    label: string;
    checked?: boolean;
    name?: string;
    value?: string;
    disabled?: boolean;
  } = $props();
</script>

<label class="check">
  <input type="checkbox" {name} {value} {disabled} bind:checked />
  <span>{label}</span>
</label>
