story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
elements: SettleGroup
status: accepted

A settlement reads the group's expenses first and its members second, not the other way round. A
member never leaves a group, so every payer of an expense already read is in the member list read
after it. Read the other way, a person who joins and pays between the two reads leaves an expense
whose payer has no balance, and the amounts no longer add up to zero.

No play can place a write between the two reads, so the build's own test holds this.
