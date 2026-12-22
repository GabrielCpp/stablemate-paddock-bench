# Staff Sign In

Staff Sign In lets agents and admins in with their company account and turns everyone else away.

Nobody has a password in the portal. A person signs in at the company's sign-in page and comes back to the page they asked for. This page covers coming in, leaving and being refused.

## Feature

The header shows the person's name and a button "Sign out" on every page.

A sign-in lasts a day. The admin pages are for admins, and the rest is for agents and admins. A customer is refused everywhere.

A sign-in and a refusal hold these values.

```text
account  the person's company account
session  the sign-in of one browser
address  the page asked for
```

## Contract

Every page asks who the person is before it shows anything.

### `sign_in`

Proves who a person is.

For the agent.

- `account`: picked or typed at the company's sign-in page.

Returns the page first asked for, with the person's name in the header.

#### Failure modes

- When the sign-in took too long: the page reads "Sign-in expired" with "Try again".
- When the sign-in cannot be completed: the page reads "Sign-in failed" with "Try again".
- When the session cannot be renewed: the person is sent to sign in again.

### `sign_out`

Ends the session on this browser.

For the agent.

- `session`: the current one.

Returns the sign-in page, and no page of the portal opens without signing in again.

#### Failure modes

- When the session is already gone: the person lands on sign-in.

### `refuse`

Turns a signed-in person away from a page their role may not open.

For the agent.

- `address`: the page asked for.

Returns a page headed "Forbidden" that reads "Your role (agent) cannot open this page." with the person's role, and a link "Back".

#### Failure modes

- When a customer opens any page: the same refusal names the customer role.

## Never knows

Staff Sign In says who a person is and which pages open. It never knows the person's password. That belongs to the company's sign-in service.
