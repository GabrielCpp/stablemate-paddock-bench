# Cells whose intent no source settles

1. `CreateTeam`, `UpdateTeam` and `SetTeamMembers` move a person into a team on their profile, and the team they came
   from keeps them in `member_ids`, and keeps them as `lead_id` when they led it. `Service.syncMembers`
   (`user/service/service.go`) writes the profiles and leaves every other team as it was. A profile names one team, so
   the old team's list no longer matches who works in it. The book plays it as the service does: in `AnAdminBuildsATeam`,
   `ListTeams` shows Workplace still listing Alex after he leads the night desk. Nothing says whether the old team should
   let them go.

2. `SetPreferences` keeps any language and any time zone it is sent. `Service.SetPreferences` checks neither, and the
   proto names no list of either. The book sends `fr`, `de` and `America/Montreal`. Nothing says whether a value the desk
   cannot use should be refused.
