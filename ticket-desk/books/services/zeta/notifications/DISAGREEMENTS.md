# Where the source and the app disagree

## 1. An SLA event for a team the user service does not know notifies nobody

- Step: `ATimerNearsBreach` and `ATimerBreaches` with team `night-shift` and assignee `alex`, in the journey
  `ABreachOnAnUnknownTeam`; a hand probe before the book found it first.
- Source: `Dispatch.resolve` asks `userDirectory.TeamLead` for the lead and goes on without one when the error is
  `apperr.KindNotFound`, so the assignee is still told.
- App did: the user service answers a gRPC NOT_FOUND status, which `apperr.Is` does not recognise. `resolve` returns the
  error, the dispatcher fails the message and the queue retries it until it lands in the dead letter queue. Alex is never
  told.
- Classification: app wrong. The model keeps the intended notification for the assignee, and `HearBreachWarning` and
  `HearBreach` declare the defect, so the journey reports KNOWN.

## 2. A kind, a title or a push token of spaces alone is taken

- Step: the input classes `SendNotification kind blank`, `SendNotification title blank` and
  `RegisterDevice push_token blank` of a targeted run.
- Source: `Service.Send` refuses "recipients, kind and title are required" and `Service.RegisterDevice` refuses
  "push_token is required", both meaning a value must be given.
- App did: each check compares with the empty string only, so text of spaces passes: the notification goes out with a
  blank kind or title, and a phone is registered under a blank token.
- Classification: app lenient. The model follows the app's check, and the service declares a `Diverges` for each class.

## 3. Unregistering with no push token answers OK

- Step: the input classes `UnregisterDevice push_token missing` and `UnregisterDevice push_token blank`.
- Source: `RegisterDevice` refuses a phone with no token; `UnregisterDevice` names one phone by its token.
- App did: `Service.UnregisterDevice` checks nothing and deletes the caller's row of the empty token, which no phone
  has, and answers OK.
- Classification: app inconsistent with RegisterDevice. The model removes nothing and the service declares a
  `Diverges` for both classes.

## 4. A recipient the user service does not know makes the dispatcher fail and retry the whole event

- Step: `AReportIsReady` naming `nobody-goes-by-this` beside Morgan and Dana, in `AReportReachesItsReaders`.
- Source: `Dispatch.deliver` returns nil for a person the user service does not find, meaning such a recipient is
  skipped quietly.
- App did: the user service's NOT_FOUND is a gRPC status, not an `apperr` error, so `deliver` returns it and the
  message is retried until the dead letter queue takes it. The known recipients are told once, on the first try, since
  a retry finds their rows already written.
- Classification: app wrong, and out of the book's sight: every inbox reads the same as when the recipient is skipped.
  The model skips the recipient, as the source intends.
