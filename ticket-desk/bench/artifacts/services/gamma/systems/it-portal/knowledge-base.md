# Knowledge Base

The Knowledge Base holds the help articles agents write and customers search.

An agent opens "Knowledge" to find an article, write one or change one. An article is "Draft", then "Published", and may be "Archived". Only a published article can be linked to a ticket or read by a customer. This page covers finding, writing, publishing and archiving.

## Feature

The list shows cards, newest change first, and an article page holds the text and its editor.

An article shows its status, how many readers found it helpful or not, and the tickets that use it. The editor shows a preview of the text while the agent types.

An article and a search hold these values.

```text
words     the text to search
status    draft, published or archived
category  one of the five categories
title     the name of the article
body      the text of the article
tags      short words that find it
article   the article an agent changes
```

## Contract

Writing keeps a draft unseen by customers until the agent publishes it.

### `find_article`

Finds articles by words, status and category.

For the agent.

- `words`: words of three letters or more, looked for in title, tags and body.
- `status`, `category`: one value, or any.

Returns matching cards. With none, it reads "No articles match."

#### Failure modes

- When only short or common words are given: nothing matches.
- When the articles cannot be read: an error page shows a number and the reason.

### `write_article`

Makes a draft or saves changes to an article.

For the agent.

- `title`: up to 200 characters, required.
- `body`: Markdown up to 20000 characters, required.
- `category`: hardware, software, access, network or other.
- `tags`: up to 10, separated by commas, saved in small letters once each. Clearing them removes them.

Returns the draft page after "Create draft", or "Article saved." after "Save". Saving keeps the status.

#### Failure modes

- When the title or body is blank: the page reads "A title and a body are required."
- When the article is archived: it cannot be edited, and no editor is offered.
- When there are too many tags: the page says the limit and keeps the old article.

### `publish`

Shows an article to customers and offers it on tickets.

For the agent.

- `article`: a draft or an archived one.

Returns "Article published." and the status "Published".

#### Failure modes

- When the service refuses: the page shows the reason and the status stays.

### `archive`

Takes an article away from customers and keeps it.

For the agent.

- `article`: one that is not archived.

Returns "Article archived." and the status "Archived".

#### Failure modes

- When the service refuses: the page shows the reason and the status stays.

## Never knows

The Knowledge Base keeps articles and counts their votes. It never knows whether an article solved a problem. That belongs to the ticket that links it.
