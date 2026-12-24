story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
status: accepted

The settlement lives in its own package, `api/internal/core/services/settlement`, with its own controller, and not as a method of the expense service.

The question was where the split goes. `systems/expense-split/expense.md` says an expense "never knows how the bill is split. That belongs to Settlement", and `api/internal/app/container.go` wires one service and one controller per feature. Those two decided Q4 of the grill of story BENC-01KYX0KQZJ1W3B35EVBW6602BA. The package declares narrow ports for the group, member and expense repositories, and the split is a pure function in it.
