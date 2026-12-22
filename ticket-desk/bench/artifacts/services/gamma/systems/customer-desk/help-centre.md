# Help Centre

The Help Centre lets a customer search the published articles and say whether one helped.

Agents write the articles. A customer meets them on the Help centre page, under Suggested reading on Home, and beside the new ticket form. This page covers searching, offering and rating.

## Feature

An article has a title, a body, a category and two counts of votes, so a reader can judge it before opening it.

```text
title
the start of the body
category     hardware, software, access, network or other
votes        how many found it helpful
```

## Contract

A customer searches, reads and votes, and the page offers articles by itself.

### `search(words, category)`

Finds published articles.

For the customer.

- `words`: what to look for in titles and bodies. Left empty, every article, newest first.
- `category`: one category, or "All categories", which is the start.

Returns at most 50 cards, best match first when words are given. The words and the category stay in the address.

#### Failure modes

- When nothing matches: the page reads "No articles found."
- When the article service is down: an error page shows in place of the list.

### `read_article(article)`

Shows one article with its whole body and its two vote buttons, "Yes" and "No", each with its count.

For the customer.

- `article`: the id, as in the address of the page.

#### Failure modes

- When no published article has the id: an error page shows 404 and a link "Back to the home page".

### `rate(helpful)`

Counts one vote on the article.

For the customer.

- `helpful`: yes or no.

Returns the page with "Thanks for the feedback." and the new count. The count is still there after a reload.

#### Failure modes

- When the customer already voted: the page shows "you already rated this article" and the counts stay.

### `suggest(title)`

Offers up to three articles without being asked.

For the customer.

- `title`: the title typed on the new ticket form, or on Home the title of the first open ticket.

Returns the list "These articles may already help" on the form, each opening in a new tab, once the title has three characters. On Home it fills "Suggested reading", with the newest articles when no ticket is open.

#### Failure modes

- When the article service is down: the form offers nothing and still makes the ticket, and Home reads "No articles yet."

## Never knows

The Help Centre finds articles and counts what readers think of them. It never knows whether an article solved a ticket. That belongs to the customer.
