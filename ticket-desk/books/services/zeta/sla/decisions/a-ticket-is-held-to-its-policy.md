story: none
date: 2026-11-19
elements: PolicyRecord, ListPolicies, GetPolicy, UpsertPolicy, DeletePolicy, TicketSlaRecord
sources: sla/domain/timer.go::Resolve, sla/service/events.go::Service.start, sla/service/events.go::Service.transition, sla/app/seed.go::Container.Seed

A ticket is held to the policy of its category and priority. When none exists, it falls back on the first policy of its priority in the order of category, and when its priority has none, on 480 and 2400 minutes. The seed writes five policies, so a hardware ticket of high priority falls under access/high, 30 and 240 minutes.

The targets are taken when the ticket opens. A change of policy reaches a ticket already open only when its category or priority changes, which retargets every timer still going. An admin writes a whole policy at once: proto3 cannot tell a flag left out from one turned off, so a flag left out is off.

Policies are shared records keyed by category and priority, which no cell can make its own copy of. The model starts with the five the seed wrote, and the surface puts them back before each cell, through the service's own calls as the admin. It also removes hardware/high, the one pair only a play adds a policy for.
