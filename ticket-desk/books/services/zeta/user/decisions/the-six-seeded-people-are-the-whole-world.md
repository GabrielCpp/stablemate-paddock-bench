story: none
date: 2026-11-19
elements: UserRecord, GetMe, ListUsers, ListAgents, SetRole
sources: user/service/service.go::Service.ensure, user/app/seed.go::Container.Seed, user/app/commands.go::NewRootCmd, devtools/oidcmock/oidcmock.go::DefaultUsers

The user service makes a profile the first time a person calls it, from what the identity provider says of them: the
sub, the email, the name, the phone and the role. A name left blank becomes the handle of the email with its first
letter in capitals. The stack's identity provider knows six people, the six the seed also writes, so no call can ever
make a seventh profile. The book cannot reach the first-call path for that reason: every person it plays already has a
profile, and the profile the service answers is the stored one.

So the model starts with the six seeded profiles and the two seeded teams, and the lists of profiles and of agents are
compared whole. A cell that changes a profile, its role, its team or its choices, changes it for everyone who shares the
environment, and the surface puts it back before the next cell through the service's own calls.

The service's `seed`, `get` and `list` commands are the operator's tools in the container. `seed` writes the six
profiles and two teams the model starts from; `get` and `list` print the stored rows. The book plays the gRPC calls only.
