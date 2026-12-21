---
services: [web, viewer]
---

# Answer a customer about an order

A support person is on the phone with a customer who just placed an order. They want to know whether the order went through. At the end they tell the customer what happened, and nobody else was asked. This page covers the call and what the person meets when the server is down.

## The support person finds the order during the call

The support person opened the page at the start of the shift and signed in once. [The manual](../../../../../../../services/event_viewer/systems/event-viewer/manuals/events-page.md) walks each step, [the design page](../../../../../../../services/event_viewer/systems/event-viewer/events-page.md) says how the page behaves, and [the mockup](../mockups/answer-a-customer-about-an-order.html) draws it.

- The customer places the order, and it shows above the others within 15 seconds.
- The person reads the type and the source of the first row.
- A person allowed to read details also reads the number of the order.

## The page keeps its rows when the server is down

The server can stop while the call is under way. [The design page](../../../../../../../services/event_viewer/systems/event-viewer/events-page.md) says what the page keeps.

- The page warns that it cannot reach the server, and the orders already shown stay.
- The warning leaves by itself when the server answers again.

## What the journey leaves out

The person answers from the first rows of one page. An order older than the 20 newest events is not there, and the person asks the order program's team.
