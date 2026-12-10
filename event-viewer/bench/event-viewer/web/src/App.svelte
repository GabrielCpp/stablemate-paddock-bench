<script>
  import { onMount } from "svelte";
  import { createAuth0Client } from "@auth0/auth0-spa-js";
  import { initialize } from "launchdarkly-js-client-sdk";
  import { FLAGS_DOWN, REFRESH_MS, SERVER_DOWN, answered, detailText, failed, first } from "./list.js";

  const config = window.__config ?? {};
  const FLAG = "show-event-detail";

  let list = $state(first);
  let detail = $state(false);
  let flagsDown = $state(false);
  let signedIn = $state(false);
  let auth;

  async function signIn() {
    await auth.loginWithRedirect();
  }

  async function refresh() {
    try {
      const token = await auth.getTokenSilently();
      const reply = await fetch("/api/events", { headers: { Authorization: `Bearer ${token}` } });
      if (!reply.ok) throw new Error(`the server answered ${reply.status}`);
      list = answered(list, await reply.json());
    } catch (error) {
      if (error?.error === "login_required" || error?.error === "missing_refresh_token") return signIn();
      list = failed(list);
    }
    setTimeout(refresh, REFRESH_MS);
  }

  function watchFlag(email) {
    const flags = initialize(config.ldClientId, { kind: "user", key: email }, {
      baseUrl: config.ldBaseUri, streamUrl: config.ldBaseUri, eventsUrl: config.ldBaseUri, streaming: true,
    });
    const read = () => { detail = flags.variation(FLAG, "off") === "on"; };
    flags.on("ready", () => { flagsDown = false; read(); });
    flags.on("failed", () => { flagsDown = true; detail = false; });
    flags.on(`change:${FLAG}`, read);
  }

  onMount(async () => {
    auth = await createAuth0Client({
      domain: config.authDomain,
      clientId: config.authClientId,
      cacheLocation: "localstorage",
      authorizationParams: { audience: config.authAudience, redirect_uri: window.location.origin },
    });
    if (window.location.search.includes("code=")) {
      await auth.handleRedirectCallback();
      window.history.replaceState({}, "", "/");
    }
    if (!(await auth.isAuthenticated())) return signIn();
    const user = await auth.getUser();
    signedIn = true;
    watchFlag(user.email);
    refresh();
  });
</script>

{#if signedIn}
  <main data-testid="event-list">
    <h1>Events</h1>
    {#if list.serverDown}
      <p role="alert" data-testid="server-down">{SERVER_DOWN}</p>
    {/if}
    {#if flagsDown || list.detailUnavailable}
      <p role="status" data-testid="flags-down">{FLAGS_DOWN}</p>
    {/if}
    {#if list.loaded && list.events.length === 0}
      <p data-testid="no-events">No events yet.</p>
    {:else}
      <table aria-label="Events">
        <thead>
          <tr>
            <th>Type</th>
            <th>Source</th>
            <th>Stored</th>
            {#if detail && !flagsDown}<th data-testid="detail-column">Detail</th>{/if}
          </tr>
        </thead>
        <tbody>
          {#each list.events as event (event.id)}
            <tr data-testid="event-row" data-id={event.id}>
              <td data-testid="event-type">{event.type}</td>
              <td data-testid="event-source">{event.source}</td>
              <td data-testid="event-stored">{event.storedAt}</td>
              {#if detail && !flagsDown}<td data-testid="event-detail">{detailText(event)}</td>{/if}
            </tr>
          {/each}
        </tbody>
      </table>
    {/if}
  </main>
{/if}
