# Account

The Account says who the customer is and how the app treats them.

A customer signs in once with their company account and stays signed in until they sign out. They choose which news reaches them and in what language and time zone. This page covers getting in, the settings and getting out.

## Contract

The customer gets in, sets their choices and gets out.

### `sign_in`

Lets the customer prove who they are on the company sign-in page. There is no password of its own.

For the customer.

Returns the Home screen. A customer who is not signed in sees only the sign-in screen.

#### Failure modes

- When the sign-in fails or is given up: the sign-in screen stays and says the sign-in failed, with the reason.

### `keep_session`

Keeps the customer signed in while their proof can be renewed.

For the customer.

Returns the screen they were on, with no question asked.

#### Failure modes

- When the company refuses to renew the proof: the sign-in screen comes back.
- When the network or the sign-in service is down: the customer stays signed in and is told the screen could not load.

### `choose_channel(kind, channel, on)`

Says whether one sort of news reaches the customer by push or by text.

For the customer.

- `kind`: the sort of news, such as a new comment or a missed deadline.
- `channel`: push or text. News in the app cannot be turned off.
- `on`: whether the box is ticked.

Returns the box in its new state, still so when the settings are opened again.

#### Failure modes

- When the choice cannot be saved: the box goes back and the customer is told something went wrong.

### `save_setting(name, value)`

Keeps the customer's language or time zone once they confirm it on the keyboard.

For the customer.

- `name`: language or time zone.
- `value`: what was typed, such as fr-CA.

Returns the same value when the settings are opened again.

#### Failure modes

- When the value is refused or cannot be saved: the customer is told something went wrong, and the old value is kept.

### `sign_out`

Ends the customer's time in the app on this phone.

For the customer.

Returns the sign-in screen. No ticket, news or banner of the customer stays in view.

#### Failure modes

- When the network is down: the customer is signed out of the phone all the same.

## Lexicon

- **Proof**: what the company sign-in gives the app to show who is calling.
- **Push**: news shown on the phone by the phone itself.
- **Text**: news sent as a text message.

## Never knows

The Account lets the customer in and keeps their choices. It never knows their tickets or what the news says. That belongs to the [Ticket](ticket.md) and the [Inbox](inbox.md).
