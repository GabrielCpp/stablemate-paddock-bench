---
type: screen
slug: help-centre
title: Help centre
---
# Help centre

The published help articles, newest first, each as a card with its title, the start of its
body, its category and how many readers found it helpful. A search box and a category select
narrow the list, and a card opens the [article](article.md).

The search form is a plain GET form, so the query lives in the address as `?q=` and the
category as `&category=`. With a query, the help centre searches every article and the page
keeps the published ones in the chosen category. Without one, it lists the published articles
of the chosen category, or of every category. The categories are `hardware`, `software`,
`access`, `network` and `other`.

- route: /help
- requires:
  - [Signed-in Casey](../../fixtures/signed-in-casey.md)
- params:
  - q — optional search text, trimmed
  - category — optional article category
- code: `repo://gamma/apps/customer-ui/src/routes/help/+page.svelte` @2813051749f6

## Components

### help-centre-heading

- role: heading
- name: Help centre
- verify: visible(locator="#help-centre-heading", text="Help centre")

### search-box

- role: searchbox
- name: Search articles
- verify: attribute(locator="#search-box", name="placeholder", equals="Search articles")

### category-select

- role: combobox
- name: Category
- verify: value(locator="#category-select", equals="")
- code: `repo://gamma/packages/common/src/domain.ts::articleCategories` @b5087eb472b9

### search-button

- role: button
- name: Search
- verify: visible(locator="#search-button", text="Search")

### article-list

- selector: div.grid-cards
- role: generic
- name: none
- verify: visible(locator="#article-list", text="found this helpful")
- code: `repo://gamma/apps/customer-ui/src/routes/help/+page.server.ts::load` @7187814f00fa
- code: `repo://gamma/packages/protobuf/src/gen/knowledge/v1/knowledge_pb.ts::KnowledgeService` @4bd7aa2f1524

### fresh-article-card

- role: link
- name: Printer queue is stuck {…}
- verify: visible(locator="#fresh-article-card", text="@fresh-article.title")
- fixture: fresh-article
- code: `repo://gamma/packages/common/src/components/ArticleCard.svelte` @5f316dabb109
- leads-to: [Article](article.md)

## Interactions

### search

- on: [Search button](#search-button)
- trigger: click
- role: button
- name: Search
- fixture: fresh-article
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#search-button", activates="Enter")
- when: the search box holds "VPN"
  - arrange: fill(locator="#search-box", value="VPN")
- does:
  - the address takes the query and the list keeps the one article about the VPN
- verify: url(equals="/help?q=VPN&category=")
- verify: visible(locator="#article-list", text="Connect to the VPN from home")
- verify: hidden(locator="#fresh-article-card")

### search-with-no-match

- on: [Search button](#search-button)
- trigger: click
- role: button
- name: Search
- fixture: fresh-article
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#search-button")
- when: the search box holds a word no article contains
  - arrange: fill(locator="#search-box", value="zebra")
- extends: [search](#search)
- does:
  - the list is replaced by "No articles found."
- verify: visible(locator="#article-list", text="No articles found.")
- verify: hidden(locator="#fresh-article-card")

### filter-by-category

- on: [Search button](#search-button)
- trigger: click
- role: button
- name: Search
- fixture: fresh-article
- keyboard: Tab to focus, Enter to submit
- verify: focusable(locator="#search-button")
- when: the search box is empty and the category is hardware
  - arrange: select(locator="#category-select", option="hardware")
- extends: [search](#search)
- does:
  - the list keeps the hardware articles and drops the others
- verify: visible(locator="#article-list", text="My laptop will not start")
- verify: hidden(locator="#fresh-article-card")
- verify: url(equals="/help?q=&category=hardware")

## Screen states

### loaded

- shows:
  - [Help centre heading](#help-centre-heading)
  - [Search box](#search-box)
  - [Search button](#search-button)
- fixture: signed-in-casey

## Passages

### search-the-help-centre

- from: [Loaded](#loaded)
- steps:
  - [search](#search)
- to: [Loaded](#loaded)
- requests:
  - GET /help/__data.json
