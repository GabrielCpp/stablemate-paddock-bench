---
type: flow
slug: save-a-queue-view
title: Save a queue view
---
# Save a queue view

An agent narrows the queue to critical tickets and keeps that selection under a name, so the
next visit reopens it in one click. The view lives in this browser, as
[saved views](../concepts/saved-views.md) says.

- fixture: portal-agent
- start: an agent may name and save a view of the queue
- verify: visible(locator="../gui/screens/queue.md#save-view")
- steps:
  - [Queue loaded](../gui/screens/queue.md#loaded)
  - [Save the view](../gui/screens/queue.md#save-a-view)
  - [Queue loaded](../gui/screens/queue.md#loaded)
- end: the view's link stays in the saved-views row after the page reloads
- verify: visible(locator="../gui/screens/queue.md#saved-views-row", text="Critical only")
