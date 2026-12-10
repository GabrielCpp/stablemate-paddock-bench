---
type: flow
slug: rate-an-article
title: Rate an article
---
# Rate an article

Dana opens a new article by its address, answers that it helped, and finds the count kept after
reloading the page.

- steps:
  - [open-article-to-rate](../gui/screens/article.md#open-article-to-rate)
  - [Article unrated](../gui/screens/article.md#unrated)
  - [Rate it helpful](../gui/screens/article.md#rate-it-helpful)
  - [open-article-to-rate](../gui/screens/article.md#open-article-to-rate)
  - [Article rated helpful](../gui/screens/article.md#rated-helpful)
- fixture: fresh-article
- fixture: dana-article-to-rate
- end: after the reload, the Yes button counts one answer and the No button none
- verify: visible(locator="../gui/screens/article.md#helpful-yes-once", text="Yes (1)")
- verify: visible(locator="../gui/screens/article.md#helpful-no-unrated", text="No (0)")
