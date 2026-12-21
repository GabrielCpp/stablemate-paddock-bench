# Support people watch orders arrive on one page

Support people learn today about an order by asking a colleague. They get a page that lists what happened and stays true while it is open. This page covers the journey, the decisions, the constraints and what a reviewer accepts.

## User Journeys

A support person keeps [the events page](../../../../../../services/event_viewer/systems/event-viewer/events-page.md) open during a shift and looks up when a customer calls.

- A support person finds the order of the customer on the phone, as [answer a customer about an order](journeys/answer-a-customer-about-an-order.md) walks it.

## Architecture Decisions

Each choice below shapes what a support person sees. [The system page](../../../../../../services/event_viewer/systems/event-viewer.md) holds the parts they bind.

- D1 (R1). The list keeps an event once, because [the bus may bring a message twice](../../../../../../services/event_viewer/systems/event-viewer/delivery.md) and one order must count once.
- D2 (R2). The page asks for the list again by itself, because a support person on the phone presses no button.
- D3 (R3). The page uses [the company's own sign-in](../../../../../../services/event_viewer/systems/event-viewer/sign-in.md), because a second account would be one more to close when somebody leaves.
- D4 (R4). The terminal reads the same list as the page, so an operator and a support person never see two orders of events.

## Constraints

These hold on every visit. [The events page](../../../../../../services/event_viewer/systems/event-viewer/events-page.md) states what each one looks like.

- A failure of the server takes no row away from an open page.
- The words of an event reach only the people allowed to read them, as [the detail switch](../../../../../../services/event_viewer/systems/event-viewer/detail-switch.md) decides.

## Acceptance

A reviewer signs in, leaves the page open and places orders. [The manual](../../../../../../services/event_viewer/systems/event-viewer/manuals/events-page.md) holds each walk.

- For R1, the order placed last is on the first row.
- For R2, an order placed while the page is open shows within 15 seconds.
- For R3, a visitor with no account sees the company's sign-in page and no event.
- For R4, [the terminal command](../../../../../../services/event_viewer/systems/event-viewer/manuals/evctl.md) sends an order and then prints it.

## What the page leaves out

This area gives support people one current list. It offers no search, no history and no alert.
