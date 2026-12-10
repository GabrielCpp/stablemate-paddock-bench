<script lang="ts">
  import { formatSize } from "../format";

  interface Uploaded {
    id: string;
    fileName: string;
    size: number;
  }

  let {
    ownerKind,
    ownerId,
    ids = $bindable([]),
    endpoint = "/api/attachments",
    label = "Attachments",
  }: {
    ownerKind: "draft" | "ticket";
    ownerId: string;
    ids?: string[];
    endpoint?: string;
    label?: string;
  } = $props();

  let uploaded = $state<Uploaded[]>([]);
  let busy = $state(false);
  let problem = $state("");
  const inputId = $props.id();

  async function pick(event: Event) {
    const input = event.currentTarget as HTMLInputElement;
    const chosen = [...(input.files ?? [])];
    busy = true;
    problem = "";
    for (const file of chosen) {
      const body = new FormData();
      body.set("file", file);
      body.set("ownerKind", ownerKind);
      body.set("ownerId", ownerId);
      const response = await fetch(endpoint, { method: "POST", body });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        problem = `${file.name}: ${payload.error ?? response.status}`;
        continue;
      }
      uploaded = [...uploaded, payload as Uploaded];
    }
    ids = uploaded.map((item) => item.id);
    input.value = "";
    busy = false;
  }
</script>

<div class="field">
  <label class="field-label" for={inputId}>{label}</label>
  <input id={inputId} type="file" multiple onchange={pick} disabled={busy} />
  {#if busy}<span class="muted">Uploading</span>{/if}
  {#if problem}<span class="field-error" role="alert">{problem}</span>{/if}
  <ul class="attachment-list" data-testid="uploaded">
    {#each uploaded as item (item.id)}
      <li>{item.fileName} <span class="muted">{formatSize(item.size)}</span></li>
    {/each}
  </ul>
  {#each ids as id (id)}
    <input type="hidden" name="attachmentId" value={id} />
  {/each}
</div>
