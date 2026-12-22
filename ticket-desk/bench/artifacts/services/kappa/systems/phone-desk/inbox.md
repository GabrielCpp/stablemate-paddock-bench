# Inbox

The Inbox holds what happened that the customer should know, and announces what is new.

A customer reads it to catch up. While the app is open, a banner tells them of news as it comes. When they return to the app, they hear what came while they were away. This page covers the list, the marks and the banner.

## Contract

The customer reads the list, and the app speaks up by itself.

### `list_notifications(order)`

Shows the customer's news under **Inbox**, the newest first.

For the customer.

- `order`: newest first or oldest first, chosen with the sort button and kept while the app runs.

Returns one entry per notification, the unread ones in bold, and a count of them on the Inbox tab. With none, it says the customer is all caught up.

#### Failure modes

- When the list cannot be loaded: it says it could not load, with the reason and a **Retry** button.

### `open_notification(notification)`

Marks one entry read and goes to what it is about.

For the customer.

- `notification`: the entry tapped.

Returns the entry no longer bold, one less on the count, and its [ticket](ticket.md) when it has one.

#### Failure modes

- When it cannot be marked: it stays unread and the customer is told something went wrong.

### `mark_all_read`

Marks every entry read. The button shows only while something is unread.

For the customer.

Returns no bold entry and no count.

#### Failure modes

- When it cannot be done: the entries stay unread and the customer is told something went wrong.

### `announce`

Shows a banner for each new notification while the app is open, and at once on coming back.

For the customer.

Returns a banner with the title and words of the news, within 30 seconds of it. Banners show one at a time, the oldest first, each for 5 seconds. A tap opens the ticket, and **Dismiss** takes the banner away. News already there when the customer signed in gets no banner.

#### Failure modes

- When the news cannot be fetched: nothing is shown, and the app tries again 30 seconds later.
- When the app is closed or out of view: the phone shows the news as a push, by the customer's choice, and the banner comes when they return.

## Lexicon

- **Notification**: one piece of news, such as a new comment on a ticket.
- **Banner**: the strip at the top of the screen that announces news.
- **Dismiss**: the button that takes a banner away.

## Never knows

The Inbox lists news and announces it. It never knows why something happened. That belongs to the [Ticket](ticket.md).
