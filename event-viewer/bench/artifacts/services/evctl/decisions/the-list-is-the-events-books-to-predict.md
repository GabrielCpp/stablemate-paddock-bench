story: none
date: 2026-12-08
elements: List, Send, ListEvents, SendOrder

evctl keeps no state of its own. What `evctl list` prints is what the events API holds, and the events book models that.
This book compares no line `evctl list` prints. It proves the list through the call the stand-in records, a GET of
`/api/events` on the events API. The line `evctl send` prints carries an id the bus picks, so it is not compared either.
The book proves the send through the OrderPlaced event the tap hears on the bus, with the order id the step gave.

A blank order id is refused the way a missing one is, with the usage line and exit code 2. An order id of spaces
names no order. Exit code 1 is never played, because only an events API that is down or a bus that is down gives it.
