---
type: flow
slug: sign-out
title: Sign out
---
# Sign out

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To settings](../gui/screens/home.md#to-settings)
  - [Sign out of the app](../gui/screens/settings.md#sign-out-of-the-app)
  - [Signed out](../gui/screens/sign-in.md#signed-out)
- fixture: signed-in-customer
- end: the app is back on the sign-in screen with no session
- verify: visible(locator="../gui/screens/sign-in.md#sign-in-button")

Signing out clears the stored session, and the router sends every route to
[Sign in](../gui/screens/sign-in.md) once no session is held.
