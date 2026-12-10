---
type: concept
slug: phone-json
title: Phone JSON
---
# Phone JSON

Every answer of the [mobile gateway](../http/mobile-gateway.md) is a JSON document with the
content type `application/json`. The phone reads all of them the same way.

## Answers

An answer is the proto3 JSON form of the message the route's rpc returns in
`repo://zeta/proto/mobilegateway/v1/mobilegateway.proto`.

- A field name is the proto field name in lowerCamelCase: `display_name` is `displayName`,
  `next_page_token` is `nextPageToken`.
- Every field is present, even when it holds its zero value. A false flag is `false`, a zero count
  is `0`, an empty text is `""` and an empty list is `[]`. A timestamp or a nested message the
  service left unset is `null`.
- A 64-bit number, such as an attachment's `size` or `resolutionRemainingMinutes`, is a JSON
  string: `"size": "9"`. A 32-bit number, such as `unreadCount` or `helpful`, is a JSON number.
- A timestamp is an RFC 3339 text in UTC, such as `"2026-10-26T09:14:03.120Z"`.
- An enum the domain services keep, such as a ticket status, a priority, a category, an asset kind
  or a scan verdict, reaches the phone as its lowercase name without the enum prefix:
  `TICKET_STATUS_PENDING_CUSTOMER` is `"pending_customer"`.
- A route that returns nothing answers the empty object `{}`.
- The spaces between members vary from one build of the gateway to the next, so a client parses
  the JSON and never compares it as text.

A request body is JSON in the same layout. The gateway accepts both `pageSize` and `page_size`,
and ignores a member it does not know. A `GET` route reads its inputs from the query string under
the proto field name, as `?page_size=3&page_token=bzoz`.

## Errors

A refused request answers a JSON error under an HTTP status:

```json
{"code": 5, "message": "ticket TD-404 not found", "details": []}
```

- `code` is the gRPC status code number.
- `message` is the reason the domain service gave, in plain words the phone may show.
- `details` is always an empty list.

| gRPC code | `code` | HTTP status | When |
| --- | --- | --- | --- |
| `INVALID_ARGUMENT` | 3 | 400 | a value is missing or out of range |
| `FAILED_PRECONDITION` | 9 | 400 | the record is in a state that refuses the action |
| `UNAUTHENTICATED` | 16 | 401 | no token, or a token the identity provider did not sign |
| `PERMISSION_DENIED` | 7 | 403 | the caller may not see or change the record |
| `NOT_FOUND` | 5 | 404 | no such record, or one the caller may not know exists |
| `UNAVAILABLE` | 14 | 503 | a domain service or the identity provider does not answer |
| `INTERNAL` | 13 | 500 | anything else, with the message `internal error` |

## Lists

A list route takes `page_size` and `page_token` and answers `nextPageToken`. A page size of 0 or
less means 25, and a page size above 100 means 100. `nextPageToken` is `""` on the last page. A
token is the base64url text of `o:<offset>`, so the token after the first three rows is `bzoz`. A
token the route did not hand out answers 400 with `invalid page token`.

- code: `repo://zeta/mobile-gateway/rest/rest.go::NewHandler` @d5451fc9f311
