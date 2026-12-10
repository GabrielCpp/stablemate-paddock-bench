story: none
date: 2026-11-19
elements: ListPolicies, GetPolicy, UpsertPolicy, DeletePolicy, ListAtRisk, GetAttainment
sources: sla/service/service.go::Service.staff, sla/service/service.go::Service.UpsertPolicy, sla/service/service.go::Service.DeletePolicy, internal/userdir/userdir.go::Caller.IsStaff

The policies, the queue of timers at risk and each team's attainment are the desk's working figures. An agent or an admin reads them, and a customer is told "only agents can use this". Only an admin writes or removes a policy, since a policy sets the targets of every ticket of its kind; an agent is told "only admins edit SLA policies". A call with no token is turned away before the service reads it.

The queue and the attainment are asked within a team only the play hands its tickets to. The book never claims a count over the whole desk, which other plays and people fill.
