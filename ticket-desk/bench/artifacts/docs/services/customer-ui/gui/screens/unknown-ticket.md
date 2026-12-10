---
type: screen
slug: unknown-ticket
title: Unknown ticket
---
# Unknown ticket

The error page a customer meets at the address of a ticket that is not theirs or does not
exist, here `TD-0`. The app's error page keeps the header and shows the status code as its
heading, the reason under it, and a link back to [Home](home.md). The ticket service's refusal
decides the code: a ticket it cannot find is 404. The same page answers any load that fails, such
as an [unknown article](unknown-article.md).

- route: /tickets/TD-0
- requires:
  - [Signed-in Dana](../../fixtures/signed-in-dana.md)
- params:
  - none
- entry: /tickets/TD-0
- code: `repo://gamma/apps/customer-ui/src/routes/+error.svelte` @ffd5cdeb508c

## Components

### status-code

- role: heading
- name: 404
- verify: visible(locator="#status-code", text="404")
- code: `repo://gamma/packages/common/src/server/errors.ts::raise` @8a893fe70bb3

### back-to-the-home-page

- role: link
- name: Back to the home page
- verify: visible(locator="#back-to-the-home-page", text="Back to the home page")
- leads-to: [Home](home.md)

## Interactions

### go-back-home

- on: [Back to the home page](#back-to-the-home-page)
- trigger: click
- role: link
- name: Back to the home page
- keyboard: Tab to focus, Enter to follow
- verify: focusable(locator="#back-to-the-home-page", activates="Enter")
- does:
  - opens Home
- verify: visible(locator="home.md#open-tickets-heading", text="Open tickets")
- code: `repo://gamma/packages/common/src/server/errors.ts::statusFor` @8a893fe70bb3

## Screen states

### shown

- shows:
  - [Status code](#status-code)
  - [Back to the home page](#back-to-the-home-page)
- fixture: signed-in-dana

## Passages

### back-home

- from: [Shown](#shown)
- steps:
  - [go-back-home](#go-back-home)
- to: [Dana loaded](home.md#dana-loaded)
- requests:
  - GET /__data.json
