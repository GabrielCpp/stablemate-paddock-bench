---
type: concept
slug: article-lifecycle
title: Article lifecycle
---
# Article lifecycle

A help article starts as a draft on the [new article](../gui/screens/new-article.md) page and is
published and archived on its [article page](../gui/screens/article.md). Customers and the ticket
page's Link an article list see published articles only.

| status | number | Publish | Archive |
| --- | --- | --- | --- |
| Draft | 1 | offered | offered |
| Published | 2 | not offered | offered |
| Archived | 3 | offered | not offered |

Saving keeps the status. A title or body left blank is refused with
`A title and a body are required.`, both when creating and when saving. Tags are one line of
comma-separated words, each trimmed, with empty ones dropped.
