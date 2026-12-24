story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
elements: GetSettlement, GetGroup, ListMembers
status: accepted

The service names every record with a UUID, so an id in any other form names nothing and reads as
not found without asking the store. The rejected path is to hand any string to the store and read
its refusals, which answered 500 for some ids and never answered the settlement for one that is not
UTF-8. A record written into the store by hand under another kind of name is not found.

Two ids still answer 400, as before, and no client holds either. One with a literal `%` in it is
refused by the generated router in plain text. A blank one is refused by the group and member routes,
while the settlement answers it 404. Holding them to 404 would mean changing how every route reads
its path.
