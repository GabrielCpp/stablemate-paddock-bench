---
type: screen
slug: article
title: Article
---
# Article

One help article: its status, how many readers found it helpful or not, the tickets that link
it, and the editor that saves changes. Publish is offered until the article is published, and
Archive until it is archived, as the [article lifecycle](../../concepts/article-lifecycle.md)
says. The book reaches this page by writing an article of its own on the
[new article](new-article.md) page, so every act below moves only that article.

- route: /knowledge/:id
- requires:
  - [Fresh article](../../fixtures/portal-article.md)
- params:
  - `id` — the article id
- detail: [Article lifecycle](../../concepts/article-lifecycle.md)
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/[id]/+page.svelte` @57db1b8df3ac
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/[id]/+page.server.ts` @a8a3cae783e9
- code: `repo://gamma/apps/it-portal/src/lib/ArticleEditor.svelte` @718a958dde8a

## Components

### article-heading

The article's title. A link above it leads back to the knowledge base.

- selector: h1
- role: none
- name: none
- verify: visible(locator="#article-heading")

### article-status

Draft, Published or Archived. A new article is a Draft.

- selector: span.chip
- role: none
- name: none
- verify: visible(locator="#article-status", text="Draft")

### article-strip

`Helpful <n>`, `Not helpful <n>` and `<n> linked tickets`, the count of tickets the knowledge
service lists as linking the article. A link is written through the ticket service, so the
count can trail a link made a moment ago.

- selector: div.strip
- role: none
- name: none
- verify: visible(locator="#article-strip", text="Not helpful 0")

### publish

- role: button
- name: Publish
- verify: visible(locator="#publish")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#publish")

### archive

- role: button
- name: Archive
- verify: visible(locator="#archive")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#archive")

### title-box

- role: textbox
- name: Title
- verify: visible(locator="#title-box")

### tags-box

- role: textbox
- name: Tags
- verify: visible(locator="#tags-box")
- keyboard: reachable by Tab
- verify: focusable(locator="#tags-box")

### save

- role: button
- name: Save
- verify: visible(locator="#save")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#save")

### linked-tickets-heading

Under it, each ticket that links the article is listed as its id and title, each a link to the
ticket. An article no ticket uses says `No ticket uses this article.`

- role: heading
- name: Linked tickets
- verify: visible(locator="#linked-tickets-heading")

### form-notice

- selector: p.notice
- role: status
- name: none
- verify: visible(locator="#form-notice", count=0)
- keyboard: none, because the notice is read rather than operated
- states: absent until a form action answers
  - fixture: portal-article
  - verify: hidden(locator="#form-notice")

## Interactions

### publish-click

- on: [publish](#publish)
- trigger: click
- role: button
- name: Publish
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#publish", activates="Enter")
- does: the article is published and the page says so
  - verify: visible(locator="#form-notice", text="Article published.")
- does: the chip reads Published
  - verify: visible(locator="#article-status", text="Published")
- does: Publish is no longer offered
  - verify: hidden(locator="#publish")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/[id]/+page.server.ts::actions` @a8a3cae783e9

### archive-click

- on: [archive](#archive)
- trigger: click
- role: button
- name: Archive
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#archive", activates="Enter")
- does: the article is archived and the page says so
  - verify: visible(locator="#form-notice", text="Article archived.")
- does: Archive is no longer offered
  - verify: hidden(locator="#archive")
- does: an archived article may be published again
  - verify: visible(locator="#publish")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/[id]/+page.server.ts::actions` @a8a3cae783e9

### save-click

- on: [save](#save)
- trigger: click
- role: button
- name: Save
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#save", activates="Enter")
- when: the tags are typed with stray spaces and an empty entry
  - arrange: fill(locator="#tags-box", value=" vpn ,wifi,, ")
- does: the article is saved and the page says so
  - verify: visible(locator="#form-notice", text="Article saved.")
- does: the editor reloads with each tag trimmed, the empty one dropped, joined by a comma and a space
  - verify: value(locator="#tags-box", equals="vpn, wifi")
- does: saving keeps the status
  - verify: visible(locator="#article-status", text="Draft")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/[id]/+page.server.ts::actions` @a8a3cae783e9

## Screen states

### draft

A draft: Publish and Archive are both offered.

- fixture: portal-agent
- shows:
  - [publish](#publish)
  - [archive](#archive)
  - [save](#save)
  - [linked-tickets-heading](#linked-tickets-heading)

### published

- fixture: none, because only a walk that publishes its own article reaches this look
- shows:
  - [archive](#archive)
  - [save](#save)
  - [publish](#publish) absent

### archived

- fixture: none, because only a walk that archives its own article reaches this look
- shows:
  - [publish](#publish)
  - [save](#save)
  - [archive](#archive) absent
