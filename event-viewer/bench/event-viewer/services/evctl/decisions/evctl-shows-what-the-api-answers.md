story: none
date: 2026-12-16
elements: List, Send, SendOrder
sources: 1baec2a

evctl keeps nothing of its own. `evctl list` prints what the events API answers the person whose token it carries, so it
is judged against that answer. How an event comes to be stored is in the viewer's book. It leaves out the detail and the time stored, which the
API gives only to some readers or reads off the handler's clock.

The API has no filter by type, so `evctl list --type` sifts the answer at the prompt. It looks only among the 20 newest
events, so an older event of that type is not printed even when fewer than 20 lines are.

`evctl send` puts an order on the same bus the orders service uses, so the handler cannot tell the two apart. The line it
prints carries an id the bus picks, which no play can predict. The send is proven by the event heard on the bus.

`evctl send` takes any order id a person types, an empty one included, and refuses only a call that gives none. Exit code 1 of `send` is never played, because only a bus that is
down gives it.
