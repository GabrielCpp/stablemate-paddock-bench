story: none
date: 2026-11-19
elements: AddComment, ListComments, CancelTicket, TransitionTicket, CommentRecord
sources: repo://zeta/ticket/service/service.go

A comment is public unless an agent marks it internal; an internal note is the desk talking to itself and only staff
read it. A move may carry a public comment from the agent, and a cancellation's reason is kept as an internal note,
"Cancelled: <reason>", so the customer is not told why in words written for the desk. A customer's reply to a ticket
pending on her puts it back in progress: the desk was waiting for exactly that. A comment names each person it
mentions with an @ that the user service knows, once, and never its author.
