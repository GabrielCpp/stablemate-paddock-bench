---
type: flow
slug: follow-a-stale-link
title: Follow a stale link
---
# Follow a stale link

Dana opens the address of a ticket that does not exist, goes back home from the error page, then
opens the address of an article that does not exist.

- steps:
  - [Unknown ticket shown](../gui/screens/unknown-ticket.md#shown)
  - [Back home](../gui/screens/unknown-ticket.md#back-home)
  - [open-unknown-article](../gui/screens/unknown-article.md#open-unknown-article)
  - [Unknown article shown](../gui/screens/unknown-article.md#shown)
- fixture: signed-in-dana
- end: the browser stays at the unknown article's address and the page names the status code
- verify: url(equals="/help/KB-0")
- verify: visible(locator="../gui/screens/unknown-article.md#status-code", text="404")
