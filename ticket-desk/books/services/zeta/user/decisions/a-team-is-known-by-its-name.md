story: none
date: 2026-11-19
elements: TeamRecord, CreateTeam, UpdateTeam, GetTeam, ListTeams
sources: user/domain/user.go::TeamID, user/domain/user.go::ValidTeamName, user/service/service.go::Service.CreateTeam, user/service/service.go::Service.UpdateTeam, internal/store/table.go::Table.PutNew

The service makes a team's id from its name: trimmed, in lower case, each run of other characters one dash. Two names
that make the same id are one team, and creating the second is refused with `already exists`. A name needs two letters
or digits and at most 80 characters. A rename keeps the id the team was created with, so `night` renamed `late` is
still found as `night`.

Teams live as long as the environment and no call removes one, so a cell's team takes a name no earlier team took.
The book writes one lower-case word, such as `ops`, and the run sends it with a dash and eight hex characters. The id
the service makes from that name is the same word with the same suffix, which is the id the book derives. A one-letter
name would be refused by the service on its own and taken once the suffix is added, so the book never sends one. The
seeded teams keep the ids and names the seed wrote, and the surface tells the client so after every reset.

`ListTeams` sorts by name as written, so capitals come before lower case.
