---
type: concept
slug: callers
title: Callers
---
# Callers

Every rpc of the [notifications service](../grpc/notifications-service.md) needs a caller. The
caller sends `authorization: Bearer <token>` metadata, and the server reads one of two kinds of
token from it.

- **A service token.** It is the shared secret every backend of the stack holds as
  `SERVICE_TOKEN`. It makes the caller a service, whose actor is `svc:<name>` when the call also
  carries `x-service-name: <name>` metadata, and `svc` otherwise. A service may call
  [SendNotification](../grpc/send-notification.md) and nothing else here.
- **A person's token.** It is an RS256 ID token the identity provider signed for the `zeta`
  audience. Its subject is the person's login. A person may call every rpc but SendNotification,
  and each one reads or changes that person's own inbox and devices alone. A token's role claim
  plays no part here beyond telling a person from a service.

The outcomes are the same on every rpc:

| the call carries | it ends with |
| --- | --- |
| no `authorization` metadata, or one that is not `Bearer <token>` | `UNAUTHENTICATED` |
| a token the identity provider did not sign, or one that expired | `UNAUTHENTICATED` |
| a person's token on SendNotification | `PERMISSION_DENIED` |
| a service token on any other rpc | `PERMISSION_DENIED` |

When the identity provider cannot be reached, a person's call ends with `UNAVAILABLE`. On the
local stack the OIDC mock is the identity provider. Its `GET /tokens/<login>` route signs a
15-minute token for any of the six seeded logins.
