# Article

The Article is a piece of help the customer reads and rates.

A customer comes to the help centre to fix a problem without waiting. They search, or tap one of the newest articles on Home. They say whether it helped. This page covers the help centre, one article and the vote.

## Contract

The customer looks for help, reads it and rates it.

### `search(words)`

Lists the published articles that hold the words typed in the help centre.

For the customer.

- `words`: what is typed. With nothing typed, the help centre lists articles to start from.

Returns at most 20 articles with title and category, for the latest words only, shortly after the typing stops. When none matches, it says no articles were found.

#### Failure modes

- When the search cannot be run: it says it could not load, with the reason and a **Retry** button that runs it again.

### `read_article(article)`

Shows one article.

For the customer.

- `article`: the one tapped.

Returns its title, its text, how many people found it helpful and the question whether it helped.

#### Failure modes

- When it cannot be loaded: it says it could not load, with the reason and a **Retry** button.

### `rate(article, helpful)`

Takes one vote on an article from one customer.

For the customer.

- `article`: the one being read.
- `helpful`: yes or no.

Returns thanks, the new count after a yes, and both buttons off while the article stays open.

#### Failure modes

- When the customer already voted on it: the count stays and they are told something went wrong.
- When the vote cannot be sent: they are told something went wrong and may try again.

## Lexicon

- **Help centre**: the screen where the customer searches the articles.

## Never knows

The Article answers a question and counts who it helped. It never knows whether the customer filed a ticket anyway. That belongs to the [Ticket Form](ticket-form.md).
