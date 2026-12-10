story: none
date: 2026-11-19
elements: TicketSlaRecord, GetTicketSla, ListAtRisk
sources: sla/domain/calendar.go::Calendar.AddBusinessMinutes, sla/domain/calendar.go::Calendar.BusinessMinutesBetween, sla/domain/timer.go::Timer.Schedule, sla/app/container.go::NewContainer

A ticket's targets are business minutes. The calendar counts from 08:00 to 18:00, Monday to Friday, in the company's time zone, Europe/Paris, as the stack's `COMPANY_TZ` and `SLA_BUSINESS_HOURS` set it. A ticket opened on a Friday evening owes nothing until Monday morning.

So a timer's due time depends on the instant its ticket opened, and its remaining minutes on the clock. The book knows neither, and leaves both unread, with the moment a timer stopped. It compares the target, whether the timer runs, waits or stopped, and its warning and breach. The at-risk queue is asked with windows far from any target: a fresh timer has its whole target left, less the few minutes its cell ran.
