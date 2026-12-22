# Sign In

Sign In proves who a person is before they read any event.

A reader signs in with the email and password of their company account, once per browser. An operator replaces the key behind every proof from time to time. This page covers how a reader comes in and how the key changes.

## Contract

The reader has one item, and the operator has the other.

### `sign_in`

Sends the reader to the company's sign-in page and brings them back to the [Events Page](events-page.md).

For the reader.

Returns the reader to the page with the events shown. A reload does not ask again.

#### Failure modes

- When the email or the password is wrong: the reader stays on the sign-in page and sees no event.
- When sign-in is down: the page warns that the server can't be reached and shows no new event.

### `replace_key`

Replaces the key that signs every new proof.

For the operator.

Returns the name of the new key. A reader who signs in after it gets a proof the list accepts within 15 seconds. A proof made before it stays good until it expires, so nobody who is signed in is sent away. A leaked key therefore still opens the list: only revoking it at the sign-in service stops that.

## Never knows

Sign In says who a person is. It never knows what they may see of an event. That belongs to the [Detail Switch](detail-switch.md).
