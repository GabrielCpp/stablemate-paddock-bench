---
type: concept
slug: ticket-card
title: Ticket card
---
# Ticket card

A ticket card is how [Home](../gui/screens/home.md) and [My tickets](../gui/screens/ticket-list.md)
show one ticket. It shows the title on up to two lines, the [status chip](ticket-status.md), then
"<id> · <category> · <last update>", and "Resolution by <time>" when the ticket has a
resolution deadline. That line turns red once the deadline is breached. A tap opens
[Ticket](../gui/screens/ticket-detail.md).

A screen reader reads the whole card as one button labelled "<title>, <status>, <category>",
for example "Webcam is blurry, Received, Hardware". The status is the gateway's own label, and
the app's label for the status code when the gateway sends none.

The category reads Hardware, Software, Access, Network or Other, and Unspecified for any other
value. Times show in the device's time zone, as "Oct 27, 2026 3:04 PM".
