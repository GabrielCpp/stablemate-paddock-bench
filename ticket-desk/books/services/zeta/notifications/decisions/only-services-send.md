story: none
date: 2026-11-19
elements: SendNotification
sources: repo://zeta/notifications/service/service.go::Service.Send

A person is notified about what happens to their tickets, timers, assets and reports. Writing into another person's inbox directly is something only another service may ask for, so SendNotification takes the service token alone. The calling service is the actor, and the dispatcher leaves it out of the recipients.
