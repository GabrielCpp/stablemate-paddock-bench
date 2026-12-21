---
type: milestone
id: EV-01MADETNVGY6GZM4M1N4D1W3CN
title: Everybody in the company reads what happened in one list
status: proposed
dependsOn: []
sourceItems: []
epics: []
---

# Everybody in the company reads what happened in one list

A support person on the phone with a customer cannot see whether an order went through. They ask the people who run the order program, and the customer waits. This release gives them one page that shows what happened, newest first. The page covers the outcomes, the release boundary, the areas and the non-goals.

## Epics

## Outcome

A support person answers a customer while the customer is still on the phone. [Event Viewer](../../../../services/event_viewer/systems/event-viewer.md) describes the whole system.

- R1. A support person sees what happened last in the company's programs without asking the people who run them.
- R2. A support person who leaves the page open sees a new order without doing anything.
- R3. Only people of the company read the list, with the account they already have.
- R4. An operator checks from a terminal that events still arrive.

## Release Boundary

The page, the company's sign-in and the program that keeps events go live on the same day. A page alone would have nothing to show, and events kept without a sign-in would be open to anybody. The release is accepted when one order placed in the shop shows on a page a support person left open. [The system page](../../../../services/event_viewer/systems/event-viewer.md) draws the way that order travels. The terminal command may land earlier, because it changes nothing for a support person.

## Areas

The release changes one area, the page that support people keep open.

- A support person sees each new order arrive at the top of a list, as [the events page](areas/events-page/area.md) describes.

## Non-Goals

The list says what happened and nothing more. [The event list](../../../../services/event_viewer/systems/event-viewer/event-list.md) sets its limits.

- A reader cannot search or filter the page.
- A reader sees the 20 newest events, and no older one.
- A reader gets no alert when an order arrives while the page is closed.

## What the owner approves

The owner approves one page and one command that show the 20 newest events to the people of the company. Search, history and alerts stay out.
