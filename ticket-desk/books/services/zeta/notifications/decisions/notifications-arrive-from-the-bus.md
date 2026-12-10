story: none
date: 2026-11-19
elements: NotificationRecord, SendNotification, BusEvent, DeliverRequest, HearTicketChange, HearBreachWarning, HearBreach, HearHandover, HearReportReady
sources: repo://zeta/notifications/handlers/dispatch.go, repo://zeta/notifications/domain/recipients.go, repo://zeta/notifications/service/service.go::Service.Send

No call of the service writes a notification. The dispatcher, a second process of the same binary, hears six detail types on the `ticket-desk` bus and writes one row per recipient. Even SendNotification only publishes `notification.requested` and answers with the event's id, so its rows land after its answer. The book therefore makes every notification with an outside event, and SendNotification's own step claims only its answer and its refusals.

The surface publishes each event as its publisher would and reads the event id the bus answers. A notification's id is the first 32 hex digits of the sha256 of `<event id>|<recipient>`, which the app uses so that a redelivered event notifies nobody twice. The surface derives the id of every notification the model expects from it, so each inbox is compared on exactly the rows the run made, whatever else a standing account holds.
