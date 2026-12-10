story: none
date: 2026-11-19
elements: ListUsers, SetRole, CreateTeam, UpdateTeam, SetTeamMembers, ListTeams, GetTeam, ListAgents
sources: user/service/service.go::Service.Caller, user/service/service.go::Service.requireAdmin, user/service/service.go::Service.requireStaff, internal/auth/verifier.go::Verifier.Verify

What a caller may do is read from their stored profile on each call, not from the token they present. An admin who
makes Dana an agent lets Dana read the teams on her very next call, and making her a customer again turns her away.
The desk's services present the shared service token and may do everything an admin may.

Listing every profile, changing a role and shaping teams are for admins: they decide who works tickets and who sees
whom. Reading the teams and the agents is for staff, agents and admins alike, since an agent hands tickets to a team.
A customer has no need to read the desk's organisation.

`ListAgents` lists the people whose role is agent. An admin is not listed there, though an admin counts as staff and
may lead or join a team.
