---
type: screen
slug: article
title: Article
---
# Article

One help article: its title, its category, its body rendered from Markdown, and the question
"Was this helpful?" with a Yes and a No button. Each button shows how many readers gave that
answer. An answer adds one to its own count, leaves the other count as it was, and thanks the
reader. The page does not remember who answered, so a reader can answer again. An id that names
no article shows [the error page](unknown-article.md). The page's
title in the browser is the article's title.

- route: /help/:id
- requires:
  - [Signed-in Dana](../../fixtures/signed-in-dana.md)
  - [Fresh article](../../fixtures/fresh-article.md)
- params:
  - id — the article id, such as `KB-2`
- code: `repo://gamma/apps/customer-ui/src/routes/help/[id]/+page.svelte` @feea503d1ce4

The claims of the components below read the run's fresh article, reached from its card in the
help centre: the `other` category, the body "Restart the printer, then clear the queue.", and
no answer yet. The interactions read articles their fixtures publish.

## Components

### article-category

- selector: p.muted
- role: paragraph
- name: none
- verify: visible(locator="#article-category", text="other")

### article-body

- selector: article.card
- role: generic
- name: none
- verify: visible(locator="#article-body", text="Restart the printer, then clear the queue.")
- code: `repo://gamma/packages/common/src/components/Markdown.svelte` @3d1ff60ecaf5

### helpful-yes-unrated

- role: button
- name: Yes (0)
- verify: visible(locator="#helpful-yes-unrated", count=1)
- states: shown on an article nobody found helpful yet
  - verify: visible(locator="#helpful-yes-unrated", text="Yes (0)")

### helpful-no-unrated

- role: button
- name: No (0)
- verify: visible(locator="#helpful-no-unrated", count=1)
- states: shown on an article nobody found unhelpful yet
  - verify: visible(locator="#helpful-no-unrated", text="No (0)")

### helpful-yes-once

- role: button
- name: Yes (1)
- verify: visible(locator="#helpful-yes-once", count=0)
- states: shown only once exactly one reader found the article helpful
  - verify: hidden(locator="#helpful-yes-once")

### helpful-no-once

- role: button
- name: No (1)
- verify: visible(locator="#helpful-no-once", count=0)
- states: shown only once exactly one reader found the article unhelpful
  - verify: hidden(locator="#helpful-no-once")

### thanks

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#thanks", count=0)
- states: shown only after the reader answered
  - verify: hidden(locator="#thanks")
- code: `repo://gamma/packages/common/src/components/FormMessage.svelte` @d3816c87cf84

## Interactions

### open-fresh-article

- on: [Article body](#article-body)
- trigger: navigate
- role: generic
- name: none
- fixture: fresh-article
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/help/@fresh-article.id")
- does:
  - titles the page with the article's title
- verify: title(equals="@fresh-article.title")
- does:
  - names the article's category
- verify: visible(locator="#article-category", text="other")
- does:
  - shows the article's body
- verify: visible(locator="#article-body", text="Restart the printer, then clear the queue.")
- does:
  - counts no answer yet on either button
- verify: visible(locator="#helpful-yes-unrated", text="Yes (0)")
- verify: visible(locator="#helpful-no-unrated", text="No (0)")
- code: `repo://gamma/apps/customer-ui/src/routes/help/[id]/+page.server.ts::load` @3f546af7374d

### open-article-to-rate

- on: [Article body](#article-body)
- trigger: navigate
- role: generic
- name: none
- fixture: dana-article-to-rate
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/help/@dana-article-to-rate.id")
- does:
  - titles the page with the new article's title
- verify: title(equals="@dana-article-to-rate.title")

### answer-yes

- on: [Helpful yes, unrated](#helpful-yes-unrated)
- trigger: click
- role: button
- name: Yes (0)
- fixture: dana-article-to-rate
- arrange: visit(path="/help/@dana-article-to-rate.id")
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#helpful-yes-unrated")
- does:
  - thanks the reader
- verify: visible(locator="#thanks", text="Thanks for the feedback.")
- does:
  - the Yes count goes from 0 to 1
- verify: visible(locator="#helpful-yes-once", text="Yes (1)")
- does:
  - the No count stays at 0
- verify: visible(locator="#helpful-no-unrated", text="No (0)")

### answer-no

- on: [Helpful no, unrated](#helpful-no-unrated)
- trigger: click
- role: button
- name: No (0)
- fixture: dana-article-to-rate
- arrange: visit(path="/help/@dana-article-to-rate.id")
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#helpful-no-unrated")
- does:
  - the No count goes from 0 to 1
- verify: visible(locator="#helpful-no-once", text="No (1)")
- does:
  - the Yes count stays at 0
- verify: visible(locator="#helpful-yes-unrated", text="Yes (0)")

## Screen states

### unrated

- shows:
  - [Helpful yes, unrated](#helpful-yes-unrated)
  - [Helpful no, unrated](#helpful-no-unrated)
- fixture: fresh-article

### rated-helpful

- shows:
  - [Helpful yes, once](#helpful-yes-once)
  - [Helpful no, unrated](#helpful-no-unrated)
- fixture: dana-article-to-rate

## Passages

### rate-it-helpful

- from: [Unrated](#unrated)
- steps:
  - [answer-yes](#answer-yes)
- to: [Rated helpful](#rated-helpful)
- requests:
  - POST /help/{id}
  - GET /help/{id}/__data.json
