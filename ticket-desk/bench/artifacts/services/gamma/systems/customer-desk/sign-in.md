# Sign In

Sign In proves who a customer is before they see any page.

A customer signs in with the company account and has no password of the desk's own. The proof lasts a day. This page covers coming in and leaving.

## Contract

The customer has one item to come in and one to leave.

### `sign_in`

Sends the visitor to the company's sign-in page and brings them back to the page they asked for.

For the customer.

Returns the page asked for, with the customer's name in the header beside the links Home, My tickets, New ticket, Help centre, My devices, Inbox and Settings. A reload does not ask again.

#### Failure modes

- When the sign-in took longer than ten minutes: the page reads "Sign-in expired" with a link "Try again".
- When the company sign-in refuses: the page reads "Sign-in failed" with a link "Try again".

### `sign_out`

Drops the proof and starts a new sign-in.

For the customer.

Returns the company's sign-in page. A page of the desk asked for afterwards shows the sign-in page again.

#### Failure modes

- When the proof is already gone: the customer still lands on sign-in.

## Never knows

Sign In says who a customer is. It never knows what is theirs. That belongs to the desk.
