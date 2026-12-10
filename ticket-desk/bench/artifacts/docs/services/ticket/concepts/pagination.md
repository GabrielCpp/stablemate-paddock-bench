---
type: concept
slug: pagination
title: Pages
---
# Pages

Every list call of the ticket service cuts its result into pages the same way. A page holds 25 items when `page_size` is 0 or less, the requested number from 1 to 100, and 100 when more is asked for. The reply's `nextPageToken` is the offset of the next page, `o:<offset>` encoded in unpadded URL-safe base64, so the token after a first page of one item is exactly `bzox`. The last page answers no token. A token the service did not hand out ends `INVALID_ARGUMENT`. A token past the end answers an empty page.

The list calls are [ListTickets](../grpc/list-tickets.md), [ListMyTickets](../grpc/list-my-tickets.md), [SearchTickets](../grpc/search-tickets.md), [ListComments](../grpc/list-comments.md) and [ListHistory](../grpc/list-history.md). The ticket lists also answer `total`, the number of matches across every page.
