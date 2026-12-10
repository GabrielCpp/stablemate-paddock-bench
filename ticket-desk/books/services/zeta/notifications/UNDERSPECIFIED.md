# Cells whose intent no source settles

## SendNotification's actor_id is never read

- Cell: `SendNotification` with `actor_id` set, and `AServiceAsks` with a recipient who is also the actor.
- The proto file gives the request an `actor_id`, which reads as the person the notification is on behalf of, and
  `RequestedTargets` skips the actor among the recipients. `Server.SendNotification` never passes `actor_id` on:
  `Service.Send` puts the caller's own subject there, `svc` or `svc:<x-service-name>`. So a person named both as actor
  and as recipient is notified.
- No document says which is meant. The book keeps what the app does: the actor is the calling service, and `actor_id`
  is declared as read by nothing.
