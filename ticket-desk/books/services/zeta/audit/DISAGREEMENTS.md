# Disagreements

## 1. An attachment upload is never written to the audit log

- Step: found by reading the source and the bus rules of the running stack; no run plays `UploadHeard`, because the
  event never reaches the ingest and the watch would wait on an entry that never lands.
- Source: `audit/domain/event.go::Translate` turns an `Object Created` event into an `attachment.uploaded` entry by
  `svc:attachment`, filed under the object key with its size. The bus routes in `devtools/bootstrap/bootstrap.go`
  (`Routes`, consumer `audit`) and in `tf/events.tf` (`consumers.audit`) send the audit queue only the sources
  `zeta.dynamostream`, `zeta.sla`, `zeta.reporting` and `zeta.notifications`, and no `Object Created` detail type.
  The stack's rule `to-audit` on the `ticket-desk` bus has the same pattern.
- App did: an upload reaches the attachment queue only, and the audit log holds no entry for it.
- Classification: app inconsistent. The book keeps the translation the domain code states in `RecordUpload` and
  declares `UploadHeard`, unplayed, until the routes take uploads to the audit queue.

## 2. An event whose actor is only spaces is written by nobody instead of `unknown`

- Step: found by reading the source; no run plays it.
- Source: `audit/domain/event.go::Translate` sets the actor to `unknown` when the event names nobody, then trims the
  spaces around it. An actor of spaces alone passes the first check and is trimmed to empty, and the entry's actor
  index key is then empty.
- App did: not played. The source writes an empty actor, which the store's actor index may refuse, leaving the event
  on the queue to be delivered again.
- Classification: app wrong. The model trims first and writes `unknown` for a name of spaces alone.
