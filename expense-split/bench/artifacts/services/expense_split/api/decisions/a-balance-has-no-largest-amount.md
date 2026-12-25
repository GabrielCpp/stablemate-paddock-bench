story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-25
elements: SettleExpenses, GetSettlement, Balance
status: accepted

A balance is a whole number of cents with no largest amount, and a limit on what one expense may
cost was rejected. An expense holds up to 9,223,372,036,854,775,807 cents, and a group records any
number of them, so no fixed size holds their total. The amounts of a group have to add up to zero
always, and the member who paid has to read as owed. A total of a fixed size broke both for a
group with two such expenses.

A limit on one expense would only move the point where the total breaks, unless the number of
expenses had a limit too. It would also refuse expenses the service accepts today, and no page
names such a limit.

Left out: a program that reads every number as a 64-bit float, as JavaScript does by default,
rounds an amount above 9,007,199,254,740,991 cents. The answer it was sent is exact. The amount of
one expense has the same bound for that reader. Holding it would take an amount written as text,
which the other calls do not use.
