---
type: screen
slug: unknown-article
title: Unknown article
---
# Unknown article

The error page a customer meets at the address of an article that does not exist, here `KB-0`.
It is the app's one error page, as on an [unknown ticket](unknown-ticket.md): the header, the
status code as the heading, the reason, and a link back to [Home](home.md).

- route: /help/KB-0
- requires:
  - [Signed-in Dana](../../fixtures/signed-in-dana.md)
- params:
  - none
- entry: /help/KB-0
- code: `repo://gamma/apps/customer-ui/src/routes/+error.svelte` @ffd5cdeb508c

## Components

### status-code

- role: heading
- name: 404
- verify: visible(locator="#status-code", text="404")

### back-to-the-home-page

- role: link
- name: Back to the home page
- verify: visible(locator="#back-to-the-home-page", text="Back to the home page")
- leads-to: [Home](home.md)

## Interactions

### open-unknown-article

- on: [Status code](#status-code)
- trigger: navigate
- role: heading
- name: 404
- keyboard: none, because opening an address involves no control
- arrange: visit(path="/help/KB-0")
- does:
  - answers the unknown article with the status code 404
- verify: visible(locator="#status-code", text="404")
- code: `repo://gamma/apps/customer-ui/src/routes/help/[id]/+page.server.ts::load` @3f546af7374d

## Screen states

### shown

- shows:
  - [Status code](#status-code)
  - [Back to the home page](#back-to-the-home-page)
- fixture: signed-in-dana
