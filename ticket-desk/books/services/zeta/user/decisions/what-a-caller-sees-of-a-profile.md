story: none
date: 2026-11-19
elements: GetMe, GetUser, ListUsers, ListAgents, SetRole
sources: user/service/service.go::Service.Get, user/service/service.go::Service.lookup, user/server/server.go::userToProto, user/server/server.go::usersToProto

A profile carries an email and a phone, and the service shows them by who asks. The person sees both on their own
profile. Staff and the desk's services see anyone's email, because they write to customers about their tickets. Only
the person and a service see a phone, because a phone is for the texts the notifications service sends. A customer
looking up the agent on their ticket sees the agent's name and nothing to reach them by.

A list of profiles, the agents and the answer to a role change always show the email and never the phone: they are
read by admins and staff, who work from emails.

`GetUser` finds a person by their exact sub first. Text without an `@` that is no sub is read as the handle before the
`@` of an email, in any case, so `DANA` finds Dana. Text with an `@` is an email, in any case. A role change takes the
exact sub only, so `DANA` names nobody there. The desk's services have no profile, so `GetMe` refuses them.
