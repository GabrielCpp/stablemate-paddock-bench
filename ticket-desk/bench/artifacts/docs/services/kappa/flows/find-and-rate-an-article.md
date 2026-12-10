---
type: flow
slug: find-and-rate-an-article
title: Find and rate an article
---
# Find and rate an article

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To the newest article](../gui/screens/home.md#to-the-newest-article)
  - [Article loaded](../gui/screens/article.md#loaded)
  - [Rate the article helpful](../gui/screens/article.md#rate-the-article-helpful)
  - [Article loaded](../gui/screens/article.md#loaded)
  - [Back to home](../gui/screens/article.md#back-to-home)
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To the newest article](../gui/screens/home.md#to-the-newest-article)
  - [Article loaded](../gui/screens/article.md#loaded)
- fixture: signed-in-customer
- end: the article opened again shows its helpful count from the gateway
- verify: visible(locator="../gui/screens/article.md#helpful-count")

The customer opens "Request access to a shared folder" from the newest articles on Home and
answers Yes to "Was this article helpful?". Leaving the article and opening it again reads it
from the gateway, and the buttons are offered again.

The rating goes to a seeded article. The stack is a private copy that the runbook seeds again
on every run, so the count it moves is seen by no other run. Other scenarios of the same run
rate the same article, so no claim reads the count's figure.
