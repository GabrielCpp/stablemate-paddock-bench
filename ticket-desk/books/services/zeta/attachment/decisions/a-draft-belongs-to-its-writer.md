story: none
date: 2026-11-19
elements: StartUpload, ListAttachments
sources: attachment/service/service.go::Service.StartUpload, attachment/service/service.go::Service.ownerAccess

A draft holds the files of a ticket nobody has sent yet. Its owner is the person writing it, and a draft started with
no owner is the caller's own. A customer may neither attach to nor list the drafts of someone else, and is told so with
PERMISSION_DENIED: unlike a ticket, a draft's owner is a person the caller named, so there is nothing to hide.

Staff skip every owner check. They may attach to any draft name and to any ticket id, even one the ticket service does
not hold, and they may list any owner.
