---
type: concept
slug: paging
title: Paging
---
# Paging

[ListNotifications](../grpc/list-notifications.md) and [ListUnread](../grpc/list-unread.md) cut
one page from the caller's newest-first list the same way.

- `page_size` 0 or less means 25. More than 100 means 100. Anything between is the size.
- `page_token` is the offset of the page's first entry, written `o:<offset>` and encoded as
  unpadded URL-safe base64. Empty means offset 0. So `bzox` is offset 1 and `bzoyNQ` is offset
  25.
- The page holds the entries from the offset up to the size. When entries remain after it, the
  reply's `next_page_token` is the token of the offset just past the page. On the last page it
  is empty, and grpcurl leaves it out.
- An offset at or past the end answers an empty page with no next token.
- A token that is not unpadded URL-safe base64, does not start with `o:`, or holds a negative or
  non-numeric offset ends the call with `INVALID_ARGUMENT`, `invalid page token`.

A page is cut from the list as it stands at the call. A notification that lands between two calls
shifts every later entry down by one, so the next page repeats the entry the page before ended
on.
