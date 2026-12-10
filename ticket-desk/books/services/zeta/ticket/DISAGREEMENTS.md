# Where the source, the contract and the app disagree

## 1. A person's write is refused when the SLA service saves the same ticket at the same moment

- Step: any write of a cell or a journey made within a second of an earlier change to the same ticket; the targeted
  run of 2026-11-19 met it on AddWatcher, LinkAsset, UnlinkAsset, SyncSla and TransitionTicket, about one write in a
  hundred.
- Source: `ticket/store/store.go::Store.Save` saves on the condition that the version is the one read, and
  `internal/store/table.go::Table.Transact` turns a failed condition into "the record changed, retry". The SLA service
  writes its clock with SyncSla after every change it hears of (`sla/service/events.go::Service.Apply`), which reads
  and saves the whole ticket.
- App did: FAILED_PRECONDITION "the record changed, retry", nothing written.
- Classification: app inconsistent. The clock write touches only the SLA state, which no person's write changes, yet
  the person's call fails for a write they cannot see. The book keeps the call's intended answer, and the surface sends
  a raced call again, as the message asks; see decisions/a-raced-save-is-sent-again.md.

## 2. A search for spaces lists every ticket

- Step: the input class `query blank` of SearchTickets.
- Source: `ticket/service/queries.go::Service.Search` refuses an empty query with "query is required" before it trims
  the query; `domain.RankSearch` then trims a query of spaces to nothing, which every ticket matches.
- App did: OK, the first page of the whole queue.
- Classification: app lenient. The book models what the app does with a query of spaces and declares the class a
  `Diverges`; a query of spaces is meant to be refused like an empty one.
