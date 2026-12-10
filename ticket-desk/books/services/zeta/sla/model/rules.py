"""What the SLA service refuses, each in the service's own words."""

from __future__ import annotations

from typing import Any

from ostler.book import Code, Rule

from .records import CATEGORIES, PRIORITIES, policy_key


def _staff(by: Any) -> bool:
    return bool(getattr(by, "staff", False))


def _admin(by: Any) -> bool:
    return bool(getattr(by, "admin", False))


def _ticket(a: Any, s: Any):
    return s.ticket(getattr(a, "ticket_id", None))


def _terms(a: Any):
    return getattr(a, "policy", None)


not_signed_in = Rule[Any, Any]("missing credentials", lambda a, s, by: by is None, Code.UNAUTHENTICATED,
                               why="Every call names who makes it. A call with no bearer token is turned away before the service reads it.")

staff_only = Rule[Any, Any]("only agents can use this", lambda a, s, by: not _staff(by), Code.PERMISSION_DENIED,
                            why="Policies, the at-risk queue and attainment are the support desk's working figures. "
                                "A customer sees the clock of their own ticket and nothing else.")

admin_only = Rule[Any, Any]("only admins edit SLA policies", lambda a, s, by: not _admin(by), Code.PERMISSION_DENIED,
                            why="A policy sets the targets every ticket of its category and priority is held to, so "
                                "only an admin writes or removes one. An agent reads them.")

unknown_category_or_priority = Rule[Any, Any](
    "unknown category or priority",
    lambda a, s, by: _terms(a).category not in CATEGORIES or _terms(a).priority not in PRIORITIES,
    Code.INVALID_ARGUMENT,
    why="A policy names one of the ticket service's categories and priorities, written in lower case, so that a "
        "ticket's category and priority find it.")

minutes_out_of_order = Rule[Any, Any](
    "resolution must be at least the first response and both positive",
    lambda a, s, by: (_terms(a).first_response_minutes or 0) <= 0
    or (_terms(a).resolution_minutes or 0) < (_terms(a).first_response_minutes or 0),
    Code.INVALID_ARGUMENT,
    why="A ticket is answered before it is solved, so its resolution target is never shorter than its first response.")

no_policy = Rule[Any, Any]("no policy for {category} {priority}",
                           lambda a, s, by: s.policy(policy_key(a.category or "", a.priority or "")) is None,
                           Code.NOT_FOUND)

ticket_not_found = Rule[Any, Any](
    "ticket {ticket_id} not found",
    lambda a, s, by: not _staff(by) and _ticket(a, s) is None,
    Code.NOT_FOUND,
    why="A customer's read goes through the ticket service first, which knows no ticket by this id.")

not_their_ticket = Rule[Any, Any](
    "you cannot read ticket {ticket_id}",
    lambda a, s, by: not _staff(by) and _ticket(a, s).customer != getattr(by, "handle", None),
    Code.PERMISSION_DENIED,
    why="A customer reads the clock of their own tickets only. The SLA service asks the ticket service for the ticket "
        "as the customer, and passes on the ticket service's refusal.")

no_timers = Rule[Any, Any]("no SLA timers for {ticket_id}", lambda a, s, by: _ticket(a, s) is None, Code.NOT_FOUND,
                           why="Timers start when the service hears that a ticket opened. A ticket it never heard of has none.")
