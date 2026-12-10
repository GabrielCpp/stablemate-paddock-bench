---
type: screen
slug: knowledge
title: Knowledge
---
# Knowledge

The help articles agents write for customers, in every state: drafts, published articles and
archived ones. An agent searches them, narrows them by status and category, opens one, or
starts a new one. Only a published article reaches customers and the ticket page's article
list, as the [article lifecycle](../../concepts/article-lifecycle.md) says.

- route: /knowledge
- requires:
  - [Signed-in agent](../../fixtures/portal-agent.md)
- params:
  - `q` — free text; when set, the list searches instead of filtering
  - `status` — 1 draft, 2 published, 3 archived
  - `category` — hardware, software, access, network or other
- detail: [Article lifecycle](../../concepts/article-lifecycle.md)
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/+page.svelte` @78841c44c6ca
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/+page.server.ts` @c428112c060b

## Components

### knowledge-heading

- role: heading
- name: Knowledge
- verify: visible(locator="#knowledge-heading")
- verify: title(equals="Knowledge")

### new-article

- role: link
- name: New article
- verify: visible(locator="#new-article")
- keyboard: reachable by Tab, followed by Enter
- verify: focusable(locator="#new-article")
- leads-to: [New article](new-article.md)

### search-articles

- role: searchbox
- name: Search articles
- verify: value(locator="#search-articles", equals="")
- keyboard: reachable by Tab, Enter submits the filters
- verify: focusable(locator="#search-articles")

### status-filter

- role: combobox
- name: Status
- verify: value(locator="#status-filter", equals="")

### category-filter

- role: combobox
- name: Category
- verify: value(locator="#category-filter", equals="")

### apply-filters

- role: button
- name: Apply
- verify: visible(locator="#apply-filters")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#apply-filters")

### article-cards

One card per article the filters select, at most 100: its title, its status, the opening of
its body, its category and `<n> found this helpful`. Each card is a link to its article. When
no article matches, the grid holds only the line `No articles match.`

- selector: div.grid-cards
- role: none
- name: none
- verify: visible(locator="#article-cards", text="found this helpful")

## Interactions

### go-to-new-article

- on: [new-article](#new-article)
- trigger: click
- role: link
- name: New article
- keyboard: Enter on the focused link
- verify: focusable(locator="#new-article", activates="Enter")
- does: the editor for a new article opens
  - verify: visible(locator="new-article.md#new-article-heading")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/+page.svelte` @78841c44c6ca

### search-for-nothing

- on: [apply-filters](#apply-filters)
- trigger: click
- role: button
- name: Apply
- keyboard: Enter in the search box submits the filters
- verify: focusable(locator="#apply-filters", activates="Enter")
- when: the search box holds text no article carries
  - arrange: fill(locator="#search-articles", value="zzqxjvw")
- does: the list says nothing matches
  - verify: visible(locator="#article-cards", text="No articles match.")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/+page.server.ts::load` @c428112c060b

### filter-by-status

- on: [apply-filters](#apply-filters)
- trigger: click
- role: button
- name: Apply
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#apply-filters", activates="Enter")
- when: Archived and network are chosen
  - arrange: select(locator="#status-filter", option="Archived")
  - arrange: select(locator="#category-filter", option="network")
- does: the status and category land in the address
  - verify: url(equals="/knowledge?q=&status=3&category=network")
- does: the reloaded page keeps the category selected
  - verify: value(locator="#category-filter", equals="network")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/+page.server.ts::load` @c428112c060b

### unknown-category

- on: [category-filter](#category-filter)
- trigger: navigate
- role: combobox
- name: Category
- keyboard: none, because the address is typed rather than a control operated
- when: the address names a category outside the five
  - arrange: visit(path="/knowledge?category=printers&status=4")
- does: an unknown category reads as any category
  - verify: value(locator="#category-filter", equals="")
- does: status 4, one past archived, reads as any status
  - verify: value(locator="#status-filter", equals="")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/+page.server.ts::load` @c428112c060b

### known-category

- on: [category-filter](#category-filter)
- trigger: navigate
- role: combobox
- name: Category
- keyboard: none, because the address is typed rather than a control operated
- when: the address names one of the five categories and the archived status
  - arrange: visit(path="/knowledge?category=access&status=3")
- does: the category stays selected
  - verify: value(locator="#category-filter", equals="access")
- does: status 3, archived, stays selected
  - verify: value(locator="#status-filter", equals="3")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/+page.server.ts::load` @c428112c060b

## Screen states

### loaded

- fixture: portal-agent
- shows:
  - [knowledge-heading](#knowledge-heading)
  - [new-article](#new-article)
  - [search-articles](#search-articles)
  - [apply-filters](#apply-filters)

## Passages

### start-an-article

- from: [loaded](#loaded)
- steps:
  - [go-to-new-article](#go-to-new-article)
- to: [shown](new-article.md#shown)
