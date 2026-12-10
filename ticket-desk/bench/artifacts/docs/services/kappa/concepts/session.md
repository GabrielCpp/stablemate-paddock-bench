---
type: concept
slug: session
title: Session
---
# Session

A session is what the app holds after [Sign in](../gui/screens/sign-in.md): an access token, a
refresh token, an ID token and the access token's expiry. The app keeps it in the device's
secure storage under the key `kappa.session`, so it survives a restart. A stored value the app
cannot read is deleted and counts as no session.

Every gateway request carries `authorization: Bearer <access token>` and `accept:
application/json`, and a request with a body sends it as JSON. A request the gateway answers
with 401 triggers one token refresh and one retry. Concurrent 401s share one refresh. A
session with no refresh token, or a refresh the issuer refuses, ends the session, and the
router returns to Sign in. Any other answer outside 2xx fails the action with the gateway's
`code` and `message`.

[Settings](../gui/screens/settings.md) ends the session on purpose with "Sign out".

The app is built against two addresses: `GATEWAY_URL` (default `http://10.0.2.2:8060`) and
`OIDC_ISSUER` (default `http://10.0.2.2:9000`), with the client id `OIDC_CLIENT_ID` (default
`kappa`). It builds the issuer's `/authorize` and `/token` endpoints from `OIDC_ISSUER` instead
of reading discovery, and it asks for the scopes `openid profile email offline_access`.
