---
type: flow
slug: find-a-help-article
title: Find a help article
---
# Find a help article

Casey goes from Home to the help centre and searches it for the VPN.

- steps:
  - [Home loaded](../gui/screens/home.md#loaded)
  - [To help centre](../gui/screens/home.md#to-help-centre)
  - [Help centre loaded](../gui/screens/help-centre.md#loaded)
  - [Search the help centre](../gui/screens/help-centre.md#search-the-help-centre)
  - [Help centre loaded](../gui/screens/help-centre.md#loaded)
- fixture: signed-in-casey
- end: the address holds the query and the list holds the one VPN article
- verify: url(equals="/help?q=VPN&category=")
- verify: visible(locator="../gui/screens/help-centre.md#article-list", text="Connect to the VPN from home")
- verify: hidden(locator="../gui/screens/help-centre.md#fresh-article-card")
