---
type: concept
slug: ticket-form-rules
title: Ticket form rules
---
# Ticket form rules

The rules [New ticket](../gui/screens/new-ticket.md) applies before it sends a ticket.

- The title is trimmed of leading and trailing spaces before it is checked and before it is
  sent. A title that is empty after trimming shows "Enter a title".
- A trimmed title of 120 characters is accepted. One of 121 or more shows "Keep the title
  under 120 characters".
- A description that is empty after trimming shows "Describe the problem".
- No error shows on the untouched form. Errors show once the customer typed in a field, picked
  an option or tapped "Open ticket", and they update on every keystroke.
- "Open ticket" with an error sends nothing and keeps the form.
- "Open ticket" is disabled while the ticket is being sent and while any photo is uploading.
- The category is one of Hardware, Software, Access, Network or Other, Software by default. The
  priority is Low or Normal, Normal by default.
- At most one device is linked. Tapping the chosen device again unlinks it.
- Only photos whose upload finished are linked. A failed upload stays in the list and is left
  out of the ticket.

[Report a problem](../gui/screens/report-problem.md) applies the same two "required" rules to
its fields and has no length rule.
