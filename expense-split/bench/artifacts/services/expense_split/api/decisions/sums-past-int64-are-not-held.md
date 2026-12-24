story: BENC-01KYX0KQZJ1W3B35EVBW6602BA
date: 2026-12-24
elements: SettleGroup, Balance
status: accepted

The amount of one expense is whole cents in a signed 64-bit integer, the contract's `int64`. A
balance adds up any number of them, so it is kept and answered as a whole number with no upper
bound, and a group still adds up to zero past 9223372036854775807 cents. The rejected paths are an
`int64` balance, which wraps around, and refusing an expense that was accepted until now.

A client that reads a balance past 9223372036854775807 cents into an `int64` or a double loses it,
and has to read it as a whole number of any size.
