---
type: screen
slug: help
title: Help centre
---
# Help centre

- route: help
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer searches the help centre
- params:
  - none
- code: `repo://kappa/lib/features/help/screens/help_screen.dart::HelpScreen` @d67304852aaa

The third tab of the [main shell](../../concepts/main-shell.md). On arrival it lists the
articles `GET /v1/articles` returns for an empty query, 20 at most. Each article shows its
title and its category, and a tap opens [Article](article.md).

Typing in "Search articles" shows a thin progress bar and asks `GET /v1/articles?query=<text>`
350 ms after the last keystroke, with the text trimmed. Only the answer to the latest text is
shown, so a slow answer to an older query never replaces a newer one. An answer with no
article shows "No articles found.". A failed search replaces the screen with "Could not load:
<reason>" and a Retry button.

The search field keeps its text while the customer reads an article and comes back.

The gateway of the book's stack answers the search with no article for any query, the empty
one included, while Home and New ticket list the same seeded articles. The walk therefore
checks only the empty answer here, and reaches [Article](article.md) from Home. The
[Search the help centre](../../flows/search-the-help-centre.md) journey walks this screen.

## Components

### help-title

- role: heading
- name: Help centre
- verify: visible(locator="#help-title")

### search-field

- role: searchbox
- name: Search articles
- verify: visible(locator="#search-field")

The field reads "Search articles" while it is empty. Once it holds text, the device reports the
text with the label, so the loaded look does not name the field.

### no-articles-note

- role: status
- name: No articles found.
- verify: visible(locator="#no-articles-note", text="No articles found.")

The note replaces the list whenever the latest answer holds no article. On the book's stack
every answer is empty, so the note shows on arrival.

## Screen states

### loaded

- fixture: signed-in-customer
- shows:
  - [Help title](#help-title)
- code: `repo://kappa/lib/state/help/help_view_model.dart::HelpViewModel` @1cb00ba173e3

## Interactions

### search-for-nothing-known

- on: [Search field](#search-field)
- trigger: fill(value="zzqxv")
- role: searchbox
- name: Search articles
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - shows "No articles found." when no article matches the text
- verify: visible(locator="#no-articles-note", text="No articles found.")

## Passages

### search-for-an-unknown-word

- from: [Loaded](#loaded)
- steps:
  - [Search for nothing known](#search-for-nothing-known)
- to: [Loaded](#loaded)
