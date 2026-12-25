story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-25
elements: ListMembers, GatherMembers, SettleExpenses
status: accepted

The members of a group are listed in the order they joined, sorted by the time each was added,
and no longer in the order of their random ids. The settlement hands out leftover cents in the
order the group lists its members, so a person has to be able to see and expect that order.

The service sorts the members itself after it reads them. Asking the store to sort was rejected:
that needs an index of its own in every environment, and a group has few members.

Left out: two members added in the same microsecond, or by two copies of the service whose clocks
disagree, may be listed the other way round. The order is still the same at every reading, so at
worst one leftover cent lands on the other of the two. Holding it would take a counter on the
group that every join has to change.
