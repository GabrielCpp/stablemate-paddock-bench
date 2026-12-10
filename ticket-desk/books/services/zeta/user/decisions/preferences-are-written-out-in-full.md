story: none
date: 2026-11-19
elements: GetPreferences, SetPreferences, UserRecord
sources: user/domain/user.go::DefaultPrefs, user/domain/user.go::User.EffectivePrefs, user/domain/user.go::MergePrefs, user/service/service.go::Service.Preferences, user/service/service.go::Service.SetPreferences

A person's preferences are the defaults of their role, with each kind they chose in its place. Every kind pushes and
shows in the inbox; a customer is also texted about their tickets. The inbox switch is always on, whatever is sent, so
nothing the desk sends is ever lost. A kind the desk never sends is refused, since no one would read that choice. A
language and a time zone are kept when sent and left as they were when not; with none chosen the answer says `en` and
`Europe/Paris`.

A person reads their own preferences. A service of the desk reads anyone's by sub, because the notifications service
decides how to reach each person. Another person is refused: how someone is told about things is theirs. A service has
no preferences of its own and cannot change any.

A kind once chosen stays stored, and the service reads a stored kind before the defaults of the person's current role.
The surface writes every kind of every person at the defaults of their seeded role on the first reset of a play, so the
model knows each person's preferences whatever role a cell gives them. The defaults of a role are still what each
person reads, written out.
