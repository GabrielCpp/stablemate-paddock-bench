story: none
date: 2026-12-16
elements: EvctlList, ReadNewest
status: accepted

evctl keeps nothing. The viewer cannot filter by type, so evctl filters the 20 events it was
given. An older event of that type is therefore not printed, even when fewer than 20 lines are.
