---
type: flow
slug: search-the-help-centre
title: Search the help centre
---
# Search the help centre

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To the help centre](../gui/screens/home.md#to-the-help-centre)
  - [Help loaded](../gui/screens/help.md#loaded)
  - [Search for an unknown word](../gui/screens/help.md#search-for-an-unknown-word)
  - [Help loaded](../gui/screens/help.md#loaded)
- fixture: signed-in-customer
- end: the help centre says no article matches the word
- verify: visible(locator="../gui/screens/help.md#no-articles-note", text="No articles found.")

The customer opens the help tab and searches for a word no article holds. The search changes
nothing, so the journey needs no record of its own.
