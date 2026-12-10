---
type: screen
slug: settings
title: Settings
---
# Settings

- route: settings
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer has settings
- params:
  - none
- code: `repo://kappa/lib/features/settings/screens/settings_screen.dart::SettingsScreen` @89e51d4cc4b3

The customer's preferences, read with `GET /v1/preferences`. It opens from the settings button
on [Home](home.md), over the shell.

Under "Notifications" the screen says "In-app notifications are always on." and lists the eight
[notification kinds](../../concepts/notification-kinds.md) in a fixed order. Each kind has a
Push and a Text checkbox, and an In app checkbox that is always ticked and cannot be changed.
A kind the gateway sends no preference for shows Push and Text unticked. Ticking or unticking
a box sends `PUT /v1/preferences` with the whole settings record, and the screen redraws from
the answer.

"Language" and "Time zone" are free-text fields. Submitting one from the keyboard saves its
trimmed text the same way. A refused save shows "Something went wrong: <reason>" in a snackbar.

"Sign out" ends the session on the device and the app returns to [Sign in](sign-in.md).

## Components

### settings-title

- role: heading
- name: Settings
- verify: visible(locator="#settings-title")
- code: `repo://kappa/lib/auth/auth_providers.dart::appConfig` @65c35b196e8c

### notifications-heading

- role: heading
- name: Notifications
- verify: visible(locator="#notifications-heading")
- code: `repo://kappa/lib/core/config/app_config.dart::AppConfig` @3a7b2a9d3cbf

### in-app-note

- role: status
- name: In-app notifications are always on.
- verify: visible(locator="#in-app-note")

### new-comments-kind

- role: heading
- name: New comments
- verify: visible(locator="#new-comments-kind")
- code: `repo://kappa/lib/features/notifications/notification_kind.dart::kindLabel` @ddfdd392e45f

### language-field

- role: textbox
- name: Language
- verify: visible(locator="#language-field")
- code: `repo://kappa/lib/state/settings/settings_view_model.dart::SettingsViewModel` @ba34be62c81b

While the customer edits the field, a screen reader reads its text without the label.

### saved-language

- role: textbox
- name: fr-CA
- verify: visible(locator="#language-field")

The language field reads "fr-CA" once it holds that text. The gateway keeps the language
between visits, so whether the field reads it on arrival depends on what an earlier save left.

### sign-out-button

- role: button
- name: Sign out
- verify: visible(locator="#sign-out-button")
- code: `repo://kappa/lib/auth/session_storage.dart::SecureSessionStorage` @2dc900c0877b

### settings-back-button

- role: button
- name: Back
- verify: visible(locator="#settings-back-button")
- code: `repo://kappa/lib/auth/session.dart::Session` @334f6e677958

## Screen states

### loaded

- fixture: signed-in-customer
- shows:
  - [Settings title](#settings-title)
  - [Notifications heading](#notifications-heading)
  - [In-app note](#in-app-note)

### editing

- fixture: signed-in-customer
- shows:
  - [Settings title](#settings-title)
  - [Settings back button](#settings-back-button)

The keyboard is open on a text field, and the list has scrolled the field above it, so the
notification heading is out of view.

## Interactions

### save-a-language

- on: [Language field](#language-field)
- trigger: press(key="Enter")
- role: textbox
- name: Language
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: press(locator="#language-field", key="Backspace")
- arrange: press(locator="#language-field", key="Backspace")
- arrange: press(locator="#language-field", key="Backspace")
- arrange: press(locator="#language-field", key="Backspace")
- arrange: press(locator="#language-field", key="Backspace")
- arrange: press(locator="#language-field", key="Backspace")
- arrange: press(locator="#language-field", key="Backspace")
- arrange: press(locator="#language-field", key="Backspace")
- arrange: fill(locator="#language-field", value="fr-CA")
- does:
  - saves the language, and the field shows the saved value
- verify: visible(locator="#saved-language")

### show-the-saved-language

- on: [Language field](#language-field)
- trigger: click
- role: textbox
- name: Language
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - focuses the field, which scrolls it into view with the language the gateway keeps
- verify: visible(locator="#saved-language")

### leave-settings

- on: [Settings back button](#settings-back-button)
- trigger: click
- role: button
- name: Back
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - returns to Home
- verify: visible(locator="home.md#greeting")

### sign-out

- on: [Sign out button](#sign-out-button)
- trigger: click
- role: button
- name: Sign out
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- arrange: click(locator="home.md#settings-button")
- does:
  - ends the session and shows the sign-in screen
- verify: visible(locator="sign-in.md#sign-in-button")
- code: `repo://kappa/lib/state/auth/auth_store.dart::AuthStore` @71190195ebfd

## Passages

### sign-out-of-the-app

- from: [Loaded](#loaded)
- steps:
  - [Sign out](#sign-out)
- to: [Signed out](sign-in.md#signed-out)

### back-home

- from: [Loaded](#loaded)
- steps:
  - [Leave settings](#leave-settings)
- to: [Loaded](home.md#loaded)

### home-after-editing

- from: [Editing](#editing)
- steps:
  - [Leave settings](#leave-settings)
- to: [Loaded](home.md#loaded)
