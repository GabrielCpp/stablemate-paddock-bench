---
type: milestone
title: Customers know where their ticket stands
status: approved
---

# Customers know where their ticket stands

## Outcome

Today a customer who opens a ticket sees a status word and nothing else. They do not know when IT
has committed to answer, whether that commitment is being kept, or that a ticket marked resolved
will close on its own if they say nothing. The questions go to the service desk by chat instead,
and the agents answer them by hand.

After this release the customer sees, on the web page and on the phone, the deadline their ticket
is held to and whether IT is on time with it. A customer whose ticket was resolved gets one
reminder before it closes itself, with reopening one action away. Agents see the same clock in
the queue and work the ticket closest to breach first. The commitment the SLA policy already makes
inside zeta becomes visible to the people it is made to, through every surface they use.

## Release Boundary

This is one milestone. It is complete when a customer and an agent, looking at the same ticket
on the web, on the phone and in the portal queue, read the same deadline and the same state, and
when a resolved ticket's customer has been reminded before auto-close and can reopen from the
reminder.

The clock on the three surfaces and the reminder with its reopen path must coexist at cutover:
a reminder that lands on a ticket page with no clock, or a clock on the web and none on the
phone, is not the outcome. Queue ordering in the portal may land after the clock is visible.

The first story proves one end-to-end path: a customer opens a ticket on the phone and reads its
resolution deadline and its state on the ticket screen, served through the mobile gateway from
the SLA service's timers.

## User Journeys

### Customer sees the clock

- services: customer-ui, kappa, mobile-gateway, sla

A customer opens one of their tickets, on the web or on the phone.

1. The ticket detail shows the resolution deadline as a date and time in the company time zone.
2. Beside it, one of three states: on time, due soon, breached.
3. While the ticket waits on the customer, the clock says it is paused and why in the customer's
   own words: IT is waiting for you.
4. When the ticket is resolved, closed or cancelled, the clock shows the outcome, met or missed,
   and stops.

The list of my tickets shows the same state on each row, so the customer sees at a glance which
ticket IT is late on.

States to cover: a ticket with no SLA timer yet, which happens in the seconds after creation,
shows no clock and no error. A ticket whose policy was deleted keeps the deadline it was given. A
signed-out session on either surface lands on sign-in and comes back to the same ticket.

### Agent queue sorts by breach

- services: it-portal, sla

An agent opens the queue in the portal.

1. Each row carries the ticket's state, worded the same as the customer sees it.
2. The default order is time to breach, ascending, with breached tickets first.
3. The agent can keep the order while filtering by status, team or assignee, and a saved view
   remembers it.
4. Opening a ticket from the queue shows the same deadline and state the customer sees, plus the
   first-response deadline the customer does not see.

The existing at-risk strip stays and agrees with the rows below it.

### Reminder before auto-close

- services: notifications, ticket, kappa, customer-ui

A customer's ticket was resolved and the customer has not replied.

1. One day before the close window ends, the customer gets a notification that the ticket will
   close on its own, by their own channel preferences, as every other notification.
2. The notification names the ticket and says what happens next and by when.
3. A ticket reopened or closed before the reminder is due gets no reminder.
4. The reminder goes once. A ticket that stays resolved is not reminded twice.

The customer sees the reminder in the in-app inbox on both surfaces, and as a push banner on the
phone while the app is open.

### Reopen from the reminder

- services: kappa, customer-ui, mobile-gateway, ticket

A customer taps or clicks the reminder.

1. They land on the ticket, which shows the clock's outcome and a reopen action.
2. Reopening puts the ticket back in progress and asks the customer what is still wrong, as a
   public comment.
3. The assigned agent is told, as for any status change.
4. A reminder tapped after the ticket closed lands on the closed ticket with no reopen action and
   says the ticket is closed.

## Architecture Decisions

The SLA service stays the one source of deadlines and state. No surface computes a deadline from a
policy, and no other service stores a copy of a timer. The state shown on every surface is
derived from what `GetTicketSla` returns, so the three surfaces cannot disagree.

The phone reads everything through the mobile gateway, as it does today. The gateway's ticket
detail and list responses carry what the clock needs, defined in the proto under `zeta/proto`,
and every client is regenerated from there. No surface calls the SLA service around the gateway.

The reminder is a notification kind of its own, dispatched like every other kind, with the
customer's channel preferences applied. The decision of when to remind belongs to the handler
that already closes resolved tickets, since it owns the close window. No separate scheduler.

The state vocabulary is three words wide. Any threshold behind "due soon" is one number owned by
the SLA service, not a per-surface setting.

## Constraints

- Every write to a ticket stays conditional on the version it read. The reopen path and the
  reminder path retry a lost race rather than overwrite.
- A customer never sees the first-response deadline, an internal comment, or a policy name.
- The three states are worded once and reused. No surface adds a fourth state or explains why a
  deadline moved.
- Nobody is told about their own action. A customer reopening gets no notification for it.
- The reminder respects channel preferences like every kind. in_app is always on.
- Business hours and the company time zone stay in the SLA service. A surface formats a time, it
  does not compute one.

## Acceptance

- A ticket created by a customer shows the same resolution deadline and the same state on the
  customer web page, on the phone and in the portal's ticket detail, read back from the running
  stack.
- Moving a ticket to pending customer pauses the clock on every surface. A customer comment
  resumes it.
- Resolving a ticket shows met or missed on every surface, and the state no longer changes.
- The portal queue lists a breached ticket above a ticket due soon, and a ticket due soon above
  one on time, with no filter applied and with a saved view applied.
- A ticket resolved and left alone produces exactly one reminder to its customer, on the channels
  the customer chose, one day before the close window ends. The messaging provider stub records the
  SMS when the customer chose it.
- A ticket reopened before the reminder is due produces no reminder.
- Tapping the reminder on the phone opens the ticket. Reopening from there puts the ticket in
  progress, records the customer's comment, and the assigned agent receives a status
  notification.
- The same reminder in the web inbox leads to the same ticket with the same reopen path.
- A ticket that closed before the reminder is opened shows closed and offers no reopen.
- Every client in gamma and kappa is generated from the proto in zeta, and no generated file is
  edited by hand.

## Non-Goals

- No customer-facing SLA policy page, and no explanation of how a deadline was computed.
- No change to the escalation rule, the breach thresholds, or the business calendar.
- No agent-side reminder or nudge. Agents already get breach warnings.
- No change to how notifications are delivered. The reminder is a new kind on the existing
  channels, not a new channel.
- No countdown ticking on the page. A deadline and a state are enough, and the page need not
  refresh itself to stay right.
- No reopen from the SMS text itself. The SMS names the ticket; the app and the web page are where
  the customer acts.
