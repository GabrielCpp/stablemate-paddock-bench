---
type: flow
slug: write-an-article
title: Write, publish and archive an article
---
# Write, publish and archive an article

An agent writes a help article, fixes its tags, publishes it for customers and later archives
it. The statuses follow the [article lifecycle](../concepts/article-lifecycle.md).

- fixture: portal-agent
- fixture: portal-names
- start: an agent may open an article and see the tickets that link it
- verify: visible(locator="../gui/screens/article.md#linked-tickets-heading")
- steps:
  - [Knowledge loaded](../gui/screens/knowledge.md#loaded)
  - [Start an article](../gui/screens/knowledge.md#start-an-article)
  - [Create draft](../gui/screens/new-article.md#create-draft-click)
  - [Article draft](../gui/screens/article.md#draft)
  - [Save](../gui/screens/article.md#save-click)
  - [Article draft](../gui/screens/article.md#draft)
  - [Publish](../gui/screens/article.md#publish-click)
  - [Article published](../gui/screens/article.md#published)
  - [Archive](../gui/screens/article.md#archive-click)
  - [Article archived](../gui/screens/article.md#archived)
- end: the reloaded article reads Archived with the saved tags
- verify: visible(locator="../gui/screens/article.md#article-status", text="Archived")
