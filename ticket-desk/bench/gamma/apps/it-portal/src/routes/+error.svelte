<script lang="ts">
  import { page } from "$app/state";
</script>

<main class="container stack">
  <h1>{page.status}</h1>
  <p>{page.error?.message ?? "Something went wrong."}</p>
  <p><a href="/">Back to the home page</a></p>
</main>
