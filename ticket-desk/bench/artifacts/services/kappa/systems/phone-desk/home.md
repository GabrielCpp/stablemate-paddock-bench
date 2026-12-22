# Home

Home shows the customer where things stand on one screen.

A customer lands here after signing in. They see how many tickets are open, how much news is unread and how many devices they hold. Below are their open tickets and the newest help. This page covers that screen.

## Contract

The customer looks, taps through and asks again.

### `open_home`

Greets the customer by name and shows three counts, the open tickets and the three newest articles.

For the customer.

Returns a count of **Open tickets**, **Unread** and **My devices**, each true at the moment it is read. Up to 5 open tickets follow, or a line that says nothing is open. Each count opens its own tab, and each ticket or article opens itself.

#### Failure modes

- When the screen cannot be loaded: it says it could not load, with the reason and a **Retry** button.

### `refresh_home`

Asks again, when the customer pulls the screen down or news arrives.

For the customer.

Returns the counts and lists as they are now.

#### Failure modes

- When the answer does not come: the screen keeps what it had and says something went wrong.

## Lexicon

- **Open tickets**: tickets that are not resolved, closed or cancelled.
- **Unread**: the news the customer has not opened.
- **My devices**: the company devices the customer holds. See [Device](device.md).

## Never knows

Home gathers what the other parts hold. It never knows how a ticket moves or what an article says. That belongs to the [Ticket](ticket.md) and the [Article](article.md).
