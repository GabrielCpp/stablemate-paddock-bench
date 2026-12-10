story: none
date: 2026-11-19
elements: ListNotifications, ListUnread, MarkRead, MarkAllRead
sources: repo://zeta/notifications/service/service.go::self, repo://zeta/notifications/service/service.go::Service.mark

Every read and every mark acts on the caller's own inbox, found by the subject in their token. Nobody can read another person's notifications. An id that names someone else's notification is passed over by MarkRead without a refusal and is not counted. The service token names no person, so these calls refuse it.
