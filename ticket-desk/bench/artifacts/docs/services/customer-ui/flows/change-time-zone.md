---
type: flow
slug: change-time-zone
title: Change the time zone
---
# Change the time zone

Dana types a new time zone in the notification settings, saves, and finds it kept after
reloading the page.

- steps:
  - [Settings loaded](../gui/screens/settings.md#loaded)
  - [type-time-zone](../gui/screens/settings.md#type-time-zone)
  - [Save the preferences](../gui/screens/settings.md#save-the-preferences)
  - [reopen-settings](../gui/screens/settings.md#reopen-settings)
  - [Settings loaded](../gui/screens/settings.md#loaded)
- fixture: signed-in-dana
- fixture: other-time-zone
- end: after the reload, the time zone field holds the saved zone
- verify: value(locator="../gui/screens/settings.md#time-zone-field", equals="@other-time-zone.zone")
