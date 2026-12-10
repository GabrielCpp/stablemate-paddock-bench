story: none
date: 2026-11-19
elements: CreateTeam, UpdateTeam, SetTeamMembers, TeamRecord, UserRecord
sources: user/service/service.go::Service.syncMembers, user/service/service.go::Service.checkMembers, user/domain/user.go::Add, user/domain/user.go::Unique

A profile names one team and whether its person leads it. Shaping a team writes that on each member's profile: a
member gets the team and leads it exactly when the team names them its lead. A new lead joins the members, and a lead
always stays a member, whatever list of members is sent. The old lead stays a member who no longer leads.

A member left out by `SetTeamMembers` leaves the team on their profile, when the profile still names this team. A
person moved into a new team keeps their place in the member list of the team they came from, and a lead keeps that
team's lead too: only the profile moves. `UNDERSPECIFIED.md` records that no source says whether this is meant.

Every member and the lead must be an agent or an admin who has a profile. The first one who is not is named in the
refusal, `casey is not an agent`, and nothing is written.
