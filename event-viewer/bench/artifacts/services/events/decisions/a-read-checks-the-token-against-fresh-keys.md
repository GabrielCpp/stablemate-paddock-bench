story: none
date: 2026-12-03
elements: ReadEvents, SignInDown, SIGN_IN_DOWN

The API checks each reader's token against the keys the sign-in service publishes. It keeps the keys it fetched for
`JWKS_CACHE_TTL`, ten minutes unless the setting says otherwise. When the keys are stale and the fetch fails, the read
is refused with 503 and the plain text `sign-in unavailable`. A 401 would tell the reader their token is wrong, when
the fault is the sign-in service's.

The local stack sets `JWKS_CACHE_TTL` to `0s`, so every read fetches the keys. That makes the fetch a request the book
can predict on each read, and lets a journey tell the stand-in to fail it.

The stand-in forwards the API's sign-in requests to the address the template gives `AUTH0_DOMAIN`, under that host
name. The sign-in service finds its tenant by host name, so the stand-in cannot forward to the bare container name.

The rule refuses on any answer other than 200, because the API treats every such answer as a failed fetch.

The prod environment binds the sign-in service to the vendor, the flags to LaunchDarkly and the bus to AWS. There the
stand-in is absent, so `SignInDown` is listed under "Needs the stand-in" and the sign-in requests show as not observed.
The plays reach the vendor with the clients and Alice's password exported in the `SIGN_IN_` variables and
`ALICE_PASSWORD`, and the deployed addresses in `EVENT_VIEWER_API_URL`, `EVENT_VIEWER_WEB_URL` and
`EVENT_VIEWER_SIGN_IN_URL`.
