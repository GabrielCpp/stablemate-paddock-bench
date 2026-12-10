"""What happens to a ticket at the ticket service, which the SLA service hears of on the bus, and what its own clock
finds as time passes. The surface makes each happen the way a person would: a ticket change through the ticket
service's own call, a breach the clock announced by placing that event on the bus, and a timer past its moment by
writing that moment into the service's own table, since no call of the product moves time."""

from __future__ import annotations

from ostler.book import Arrange

from . import events
from .fixtures.tickets import Ticket
from .model import actions

HANDLED = ("sla/handlers/clock.go::Clock.Handle", "sla/handlers/clock.go::Clock.Run", "sla/handlers/clock.go::NewClock",
           "sla/handlers/clock.go::serviceName", "sla/app/container.go::Container.ClockRunner",
           "sla/app/commands.go::NewRootCmd")
ESCALATION = ("sla/handlers/escalate.go::Escalate.Handle", "sla/handlers/escalate.go::Escalate.Run",
              "sla/handlers/escalate.go::NewEscalate", "sla/app/container.go::Container.EscalateRunner",
              "sla/app/commands.go::NewRootCmd")
TICKING = ("sla/handlers/clock.go::Clock.tick", "sla/handlers/clock.go::Clock.Run",
           "sla/app/container.go::Container.ClockRunner")
CHANGE = ("ticket_id", "actor", "kind", "changes", "snapshot.status", "snapshot.category", "snapshot.priority",
          "snapshot.customer_id", "snapshot.team_id", "snapshot.assignee_id", "snapshot.title", "occurred_at")


class Opens(Arrange[Ticket]):
    does = ("A ticket opens at the ticket service: the customer opens it, or an agent opens it on the customer's "
            "behalf. Both of its timers start.")
    carries = actions.OpenTicket
    heard = events.TicketChanged
    reads = CHANGE + ("snapshot.created_at",)
    source = HANDLED


class HandsToTeam(Arrange[Ticket]):
    does = "An agent hands the ticket to a team and to an agent of it. An open ticket becomes triaged."
    carries = actions.HandToTeam
    heard = events.TicketChanged
    reads = CHANGE
    source = HANDLED


class Answers(Arrange[Ticket]):
    does = "An agent writes to the customer on the ticket."
    carries = actions.AnswerTicket
    heard = events.TicketChanged
    reads = CHANGE
    source = HANDLED


class Moves(Arrange[Ticket]):
    does = "An agent moves the ticket to another status: in progress, waiting on the customer, or resolved."
    carries = actions.MoveTicket
    heard = events.TicketChanged
    reads = CHANGE
    source = HANDLED


class Replies(Arrange[Ticket]):
    does = "The customer writes on the ticket. A ticket that waited on them goes back into progress."
    carries = actions.CustomerReplies
    heard = events.TicketChanged
    reads = CHANGE
    source = HANDLED


class Reopens(Arrange[Ticket]):
    does = "The customer reopens a resolved ticket."
    carries = actions.ReopenTicket
    heard = events.TicketChanged
    reads = CHANGE
    source = HANDLED


class Reprioritises(Arrange[Ticket]):
    does = "An agent changes the ticket's priority."
    carries = actions.Reprioritise
    heard = events.TicketChanged
    reads = CHANGE
    source = HANDLED


class Cancels(Arrange[Ticket]):
    does = "An agent cancels the ticket."
    carries = actions.CancelTicket
    heard = events.TicketChanged
    reads = CHANGE
    source = HANDLED


class Escalates(Arrange[Ticket]):
    does = "The clock announces that a timer of the ticket breached, and the escalation handler hears it."
    carries = actions.Escalate
    heard = events.SlaBreached
    reads = ("ticket_id",)
    source = ESCALATION


class WarningTimeArrives(Arrange[Ticket]):
    does = "Four fifths of a running timer's target go by. The surface writes the moment into the service's table."
    carries = actions.ReachWarning
    source = TICKING


class Warns(Arrange[Ticket]):
    does = "The clock's next scan finds a running timer past its warning time and warns."
    carries = actions.Warn
    source = TICKING


class DueTimeArrives(Arrange[Ticket]):
    does = "A running timer's due time goes by. The surface writes the moment into the service's table."
    carries = actions.ReachDue
    source = TICKING


class Breaches(Arrange[Ticket]):
    does = "The clock's next scan finds a running timer past its due time and records the breach."
    carries = actions.Breach
    source = TICKING


ALL = (Opens, HandsToTeam, Answers, Moves, Replies, Reopens, Reprioritises, Cancels, Escalates, WarningTimeArrives, Warns,
       DueTimeArrives, Breaches)
