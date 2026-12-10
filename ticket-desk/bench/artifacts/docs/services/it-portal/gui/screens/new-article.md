---
type: screen
slug: new-article
title: New article
---
# New article

The editor for a new help article. It shows a live preview of the Markdown body beside the
box. Creating saves the article as a draft and opens its [article page](article.md), where it
can be published. Tags are typed as one line, separated by commas, and each is trimmed. A
category left at its default is `software`.

- route: /knowledge/new
- requires:
  - [Signed-in agent](../../fixtures/portal-agent.md)
- params:
  - none
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/new/+page.svelte` @40e1c5f7cd41
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/new/+page.server.ts` @3a9657056a77
- code: `repo://gamma/apps/it-portal/src/lib/ArticleEditor.svelte` @718a958dde8a

## Components

### new-article-heading

- role: heading
- name: New article
- verify: visible(locator="#new-article-heading")
- verify: title(equals="New article")

### title-box

- role: textbox
- name: Title
- verify: value(locator="#title-box", equals="")
- keyboard: reachable by Tab
- verify: focusable(locator="#title-box")

### category-box

The five article categories, `software` selected.

- role: combobox
- name: Category
- verify: value(locator="#category-box", equals="software")

### tags-box

- role: textbox
- name: Tags
- verify: value(locator="#tags-box", equals="")

### body-box

- role: textbox
- name: Body (Markdown)
- verify: value(locator="#body-box", equals="")
- keyboard: reachable by Tab
- verify: focusable(locator="#body-box")

### preview

The body rendered as Markdown, redrawn on every keystroke.

- selector: div.card
- role: none
- name: none
- verify: visible(locator="#preview", text="Reset the VPN", count=0)

### create-draft

- role: button
- name: Create draft
- verify: visible(locator="#create-draft")
- keyboard: reachable by Tab, activated by Enter or Space
- verify: focusable(locator="#create-draft")

### form-error

- selector: p.error
- role: alert
- name: none
- verify: visible(locator="#form-error", count=0)
- keyboard: none, because the message is read rather than operated
- states: absent until a form action refuses
  - fixture: portal-agent
  - verify: hidden(locator="#form-error")

## Interactions

### fill-title

- on: [title-box](#title-box)
- trigger: fill(value="@portal-names.article")
- role: textbox
- name: Title
- fixture: portal-names
- keyboard: typed into the focused box
- verify: focusable(locator="#title-box")
- does: the box holds the typed title
  - verify: value(locator="#title-box", equals="@portal-names.article")
- code: `repo://gamma/apps/it-portal/src/lib/ArticleEditor.svelte` @718a958dde8a

### fill-body

- on: [body-box](#body-box)
- trigger: fill(value="# Reset the VPN")
- role: textbox
- name: Body (Markdown)
- keyboard: typed into the focused box
- verify: focusable(locator="#body-box")
- does: the preview renders the typed Markdown
  - verify: visible(locator="#preview", text="Reset the VPN")
- does: the preview drops the Markdown marks
  - verify: visible(locator="#preview", text="# Reset", count=0)
- code: `repo://gamma/apps/it-portal/src/lib/ArticleEditor.svelte` @718a958dde8a

### create-draft-click

- on: [create-draft](#create-draft)
- trigger: click
- role: button
- name: Create draft
- fixture: portal-names
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#create-draft", activates="Enter")
- when: the title and the body are written
  - arrange: fill(locator="#title-box", value="@portal-names.article")
  - arrange: fill(locator="#tags-box", value=" vpn , remote ,, ")
  - arrange: fill(locator="#body-box", value="Restart the client.")
- does: the portal saves a draft and opens its page, at `/knowledge/<the new article's id>`
  - verify: url(matches="^/knowledge/(?!new$)[^/?]+$")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/new/+page.server.ts::actions` @3a9657056a77

### create-with-blank-body

- on: [create-draft](#create-draft)
- trigger: click
- role: button
- name: Create draft
- fixture: portal-names
- keyboard: Enter or Space on the focused button
- verify: focusable(locator="#create-draft", activates="Enter")
- when: the body holds only spaces
  - arrange: fill(locator="#title-box", value="@portal-names.article")
  - arrange: fill(locator="#body-box", value="   ")
- extends: [create-draft-click](#create-draft-click)
- does: the portal refuses and names what is missing
  - verify: visible(locator="#form-error", text="A title and a body are required.")
- code: `repo://gamma/apps/it-portal/src/routes/knowledge/new/+page.server.ts::actions` @3a9657056a77

## Screen states

### shown

- fixture: portal-agent
- shows:
  - [new-article-heading](#new-article-heading)
  - [title-box](#title-box)
  - [body-box](#body-box)
  - [create-draft](#create-draft)
