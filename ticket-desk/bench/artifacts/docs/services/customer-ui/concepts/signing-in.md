---
type: concept
slug: signing-in
title: Signing in
---
# Signing in

Every page of the app needs a signed-in customer, except `/healthz`, which answers `ok` to
anyone. The app signs people in with OpenID Connect against the desk's identity provider:

1. A page request without a session is sent to `/auth/login?returnTo=<the page>`. A request that
   does not accept HTML gets `401 sign in required` instead.
2. `/auth/login` starts an authorization-code sign-in with PKCE and sends the browser to the
   identity provider. It keeps the sign-in's state in a signed cookie, `customer-ui_login`, for
   ten minutes.
3. The identity provider sends the browser back to `/auth/callback`. The app checks the state,
   exchanges the code for tokens, and loads the person's name, email and role from the user
   service. A sign-in that took too long shows "Sign-in expired", and one that failed shows
   "Sign-in failed", each with a "Try again" link.
4. The session lives on the server for a day. The browser holds only a signed, HttpOnly cookie,
   `customer-ui_sid`. The server refreshes the access token shortly before it expires, and a
   failed refresh ends the session.
5. The return address must be a path on this app. Anything else returns to `/`.
6. "Sign out" in the header sends `POST /auth/logout`, which drops the session and starts a new
   sign-in.

The app lets in anyone the identity provider signs in, whatever their role, and shows them their
own tickets, devices and notifications. The local identity provider lists its seeded accounts
as buttons on a page titled "Sign in", and picking one signs that account in.
