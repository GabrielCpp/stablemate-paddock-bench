---
type: flow
slug: change-language
title: Change the language preference
---
# Change the language preference

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To settings](../gui/screens/home.md#to-settings)
  - [Save a language](../gui/screens/settings.md#save-a-language)
  - [Settings editing](../gui/screens/settings.md#editing)
  - [Home after editing](../gui/screens/settings.md#home-after-editing)
  - [To settings](../gui/screens/home.md#to-settings)
  - [Show the saved language](../gui/screens/settings.md#show-the-saved-language)
  - [Settings editing](../gui/screens/settings.md#editing)
- fixture: signed-in-customer
- end: Settings opened again shows the saved language
- verify: visible(locator="../gui/screens/settings.md#saved-language")

The customer types "fr-CA" in "Language" and submits it from the keyboard. Settings opened
again reads the preferences from the gateway, so the value proves the save. The value is the
same on every lap, so a lap that finds it already saved still proves the read-back.
