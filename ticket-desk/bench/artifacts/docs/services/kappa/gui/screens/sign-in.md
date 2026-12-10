---
type: screen
slug: sign-in
title: Sign in
---
# Sign in

- route: signIn
- requires:
  - none
- params:
  - none
- code: `repo://kappa/lib/auth/sign_in_screen.dart::SignInScreen` @e43d081a20a1

Ticket Desk is the customer's phone app for IT support. The app opens on this screen whenever
the device holds no [session](../../concepts/session.md), and the router sends every other
route here until one exists. A cleared device holds none, so the claims below need no fixture.
With a session the app opens on [Home](home.md) instead. The stack the app runs against is
brought up by the [Android emulator runbook](../../ops/android-emulator.md).

The screen shows a headset icon, the heading "Sign in", the line "Continue with your company
account." and the button "Sign in with company account". A tap starts the OIDC authorization
code flow with PKCE in a browser tab, on the issuer the app was built against. While it runs,
the button shows a spinner and takes no tap. The issuer's page lists the accounts it knows.
Picking one returns to the app through `com.example.kappa:/oauthredirect`, the app stores the
session, and the router moves to Home. A sign-in that fails shows "Sign-in failed: <reason>"
above the button and offers the button again.

The [Signed-in customer](../../fixtures/signed-in-customer.md) fixture walks this whole path
for every scenario that needs a session. The [Sign out](../../flows/sign-out.md) journey ends
here.

The journeys a customer takes start on Home: [File a ticket](../../flows/file-a-ticket.md),
[Reply to a ticket](../../flows/reply-to-a-ticket.md),
[Report a device problem](../../flows/report-a-device-problem.md),
[Find and rate an article](../../flows/find-and-rate-an-article.md),
[Search the help centre](../../flows/search-the-help-centre.md),
[Change the language preference](../../flows/change-language.md),
[Check the inbox](../../flows/check-the-inbox.md) and [Sign out](../../flows/sign-out.md).

## Components

### sign-in-heading

- fixture: none, because a cleared device opens on this screen
- role: heading
- name: Sign in
- verify: visible(locator="#sign-in-heading")
- code: `repo://kappa/lib/main.dart::main` @23fe699a22f5

### sign-in-subtitle

- fixture: none, because a cleared device opens on this screen
- role: status
- name: Continue with your company account.
- verify: visible(locator="#sign-in-subtitle")
- code: `repo://kappa/lib/app.dart::KappaApp` @5d5bb2f972da

### sign-in-button

- fixture: none, because a cleared device opens on this screen
- role: button
- name: Sign in with company account
- verify: visible(locator="#sign-in-button")
- code: `repo://kappa/lib/auth/identity_provider.dart::AppAuthIdentityProvider` @2fc74ae129f8
- leads-to: [Home](home.md)

## Screen states

### signed-out

- fixture: none, because a cleared device holds no session
- shows:
  - [Sign-in heading](#sign-in-heading)
  - [Sign-in button](#sign-in-button)
- code: `repo://kappa/lib/state/auth/sign_in_view_model.dart::SignInViewModel` @1ce08aa905d8
