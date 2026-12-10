story: none
date: 2026-11-19
elements: CompleteUpload, GetDownloadUrl, DeleteAttachment, ListAttachments, StartUpload
sources: attachment/service/service.go::Service.canSee, attachment/service/service.go::Service.load, attachment/app/tickets.go::ticketAccess.Access

Staff see every attachment. A customer sees what they uploaded, and what is attached to a ticket the ticket service
lets them read. Everything else answers NOT_FOUND with the same words as an id nobody issued, so a customer cannot
learn that another person's attachment or ticket exists. The ticket service's own refusal, missing or forbidden, is
turned into "ticket ... not found" for the same reason.

A list by ids drops what the caller may not see without a word, as it drops an id that names nothing. A list by owner
is checked once, on the owner, and then holds every attachment of that owner, whoever uploaded it.

Seeing is not acting. A customer may fetch a file an agent put on their ticket, but only its uploader, or staff,
completes or deletes it: completing says the file at the URL is the one meant, which only the person who put it there
can say.
