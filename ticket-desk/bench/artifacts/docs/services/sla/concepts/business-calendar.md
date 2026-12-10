---
type: concept
slug: business-calendar
title: Business calendar
---
# Business calendar

Every [SLA timer](sla-timer.md) counts business minutes, and the business calendar decides which
minutes count. A minute counts when it falls on a Monday to Friday, inside the business hours,
in the company's time zone. The calendar knows no public holidays.

- `COMPANY_TZ` names the time zone. It defaults to `Europe/Paris`, and the compose stack sets
  `Europe/Paris`.
- `SLA_BUSINESS_HOURS` names the hours as `HH:MM-HH:MM`. It defaults to `08:00-18:00`, so a
  business day holds 600 minutes. The service refuses to start when the closing time is not
  after the opening time.

Adding business minutes to a moment works in two steps:

1. A moment outside the hours moves to the next opening. Saturday 10:00 moves to Monday 08:00.
2. The minutes are spent day by day. A target that ends exactly at closing time is due at that
   closing time, not at the next opening.

So a ticket opened on Friday at 17:00 with a 120-minute target is due on Monday at 09:00, Paris
time. A due time is answered in UTC.

- code: `repo://zeta/sla/domain/calendar.go::AddBusinessMinutes` @742740a9adc4
- code: `repo://zeta/sla/domain/calendar.go::BusinessMinutesBetween` @742740a9adc4
- code: `repo://zeta/sla/domain/calendar.go::NewCalendar` @742740a9adc4
