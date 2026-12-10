---
type: concept
slug: access
title: Access
---
# Access

Who may open which page of the portal. Every request but the readiness route passes the same
gate, before any page loads. The [sign-in fixture](../fixtures/portal-agent.md) walks the
sign-in part, and the [admin pages](../gui/screens/admin-users.md) show the refusal.

- code: `repo://gamma/apps/it-portal/src/hooks.server.ts::handle` @f98e7663abc1

## Signing in

1. `GET /healthz` answers `ok` to anyone, signed in or not.
2. A request with no valid session is sent to `/auth/login?returnTo=<path and query>` when the
   browser asks for HTML, and answered `401 sign in required` otherwise.
3. `/auth/login` starts an authorization code flow with PKCE at the identity provider and keeps
   its state in the `it-portal_login` cookie for 10 minutes.
4. `/auth/callback` checks that state, exchanges the code, loads the user's profile and role
   from the user service, and sets the `it-portal_sid` session cookie for 24 hours. It then
   returns to `returnTo`. An expired or tampered state shows `Sign-in expired`, and a failed
   exchange shows `Sign-in failed`, each with a Try again link.
5. `POST /auth/logout` drops the session and sends the browser to `/auth/login`.

## Roles

| address | customer | agent | admin |
| --- | --- | --- | --- |
| any path starting with `/admin` | refused | refused | allowed |
| every other page | refused | allowed | allowed |

A refused request gets status 403 and a page titled `Ticket Desk` with the heading `Forbidden`,
the line `Your role (<role>) cannot open this page.` and a Back link. The match is on the path
prefix, so `/administer` is an admin path too. The header's Admin link is drawn for an admin
only.
