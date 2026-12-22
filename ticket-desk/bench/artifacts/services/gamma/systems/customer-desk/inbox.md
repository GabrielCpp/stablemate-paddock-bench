# Inbox

The Inbox keeps what changed for a customer and holds how they want to be told.

The desk makes a notice when somebody else changes a ticket or a device of the customer. It reaches them on the channels they chose and always lands here. This page covers reading notices and the settings.

## Feature

A notice says what changed in words a customer knows, such as a status by its label.

```text
title     such as "New comment on TD-3" or "TD-3 is now Resolved"
text      the comment, the ticket's title or the device's name
time      when it was sent
link      "Open ticket" when it is about a ticket
```

The settings keep a language, a time zone and, for each kind of notice, three channels: Push, Text and Inbox. The time zone starts as Europe/Paris. The Inbox channel is always on.

## Contract

The customer reads, marks and chooses. The page counts by itself.

### `notices`

Shows the last 100 notices, newest first, and the unread count in the header and on Home.

For the customer.

Returns the list. A new notice shows its title for six seconds at the bottom of any open page, and the counts rise without a reload.

#### Failure modes

- When there is no notice: the page reads "Nothing here yet."
- When the notice service is down: the Inbox page shows an error, and the other pages count no unread notice.

### `mark_read(notice)`

Marks one notice as read.

For the customer.

- `notice`: the unread notice whose "Mark as read" button was pressed.

Returns the page with "Marked as read.", the notice greyed with no button and the count one lower.

#### Failure modes

- When the notice service is down: the page shows why and the notice stays unread.

### `mark_all_read`

Marks every notice as read.

For the customer.

Returns the page with "Everything is marked as read." and no count.

#### Failure modes

- When the notice service is down: the page shows why and the counts stay.

### `save_settings(language, time_zone, channels)`

Keeps the whole settings form.

For the customer.

- `language`: a short code such as en. Left empty, the old one stays.
- `time_zone`: a zone name such as Europe/Paris. Left empty, the old one stays.
- `channels`: a tick or none for Push, Text and Inbox of each kind of notice. Inbox stays ticked.

Returns the page with "Preferences saved." and the saved values in the fields, at once and after a reload.

#### Failure modes

- When the settings service is down: the page shows why and keeps what was typed.

## Never knows

The Inbox keeps notices and the customer's choice of channels. It never knows whether a text or a push arrived on a phone. That belongs to the phone and its network.
