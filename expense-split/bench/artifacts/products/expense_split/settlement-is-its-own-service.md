date: 2026-12-25
sources: BENC-01KYX0KQZJ1W3B35EVBW6602BA
status: settled

Settlement gets a service package and a controller of its own, and a method on the expense service is rejected.

The question was where the split lives. `expense.md` says an expense never knows how the bill is split, and the code keeps one package per feature under `api/internal/core/services/`. The service declares narrow ports for the group, the bills and the members, and the split is a pure function inside it.

Decided by Q7 of the grill of story BENC-01KYX0KQZJ1W3B35EVBW6602BA: the grill recommended it and the owner accepted.

At stake: story BENC-01KYX0D5FR0Z0FWH31XRVF3QT0 also reads the bills of a group, newest first. Settlement needs no order, so it asks its port for none.
