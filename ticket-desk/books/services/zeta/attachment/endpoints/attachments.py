"""The five calls of `attachment.v1.AttachmentService`. Each class is the whole contract of one call; `carries` names
the model action the state runs for it."""

from ostler.book import STATUS, Answer, Bearer, Code, Rpc

from ..model import actions
from .shapes import ATTACHMENT, ATTACHMENTS, BY_ATTACHMENT, DOWNLOAD, LIST_ATTACHMENTS, START_UPLOAD, STARTED

SERVICE = "attachment.v1.AttachmentService/"
SERVER = "attachment/server/server.go::"
SERVING = (SERVER + "New", SERVER + "Server.Register", SERVER + "toProto",
           "attachment/app/container.go::NewContainer", "attachment/app/container.go::Container.ServeRunner",
           "attachment/app/container.go::s3Client", "attachment/app/commands.go::NewRootCmd",
           "attachment/store/objects.go::NewObjects", "attachment/service/service.go::New",
           "proto/attachment/v1/attachment.proto")
TICKET_ACCESS = ("attachment/app/tickets.go::ticketAccess.Access",)

AUTH = (Bearer(),)
NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "no token was sent")
UNSEEN = Answer(Code.NOT_FOUND, STATUS, "no attachment has this id, or the caller may not see it")


class StartUpload(Rpc):
    rpc = SERVICE + "StartUpload"
    host = "attachment"
    auth = AUTH
    body = START_UPLOAD
    answers = (
        Answer(Code.OK, STARTED, "a pending attachment and the URL to put its file at"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the owner kind, the file name, the size or a ticket's id is wrong"),
        Answer(Code.PERMISSION_DENIED, STATUS, "a customer starts a draft of someone else"),
        Answer(Code.NOT_FOUND, STATUS, "a customer names a ticket they may not read"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.StartUpload", "attachment/service/service.go::Service.StartUpload", *TICKET_ACCESS, *SERVING)
    does = ("Starts an attachment on a ticket or a draft and hands back a URL to put the file at. A customer attaches "
            "only to a ticket they may read and to their own draft; staff attach anywhere.")
    carries = actions.StartUpload


class CompleteUpload(Rpc):
    rpc = SERVICE + "CompleteUpload"
    host = "attachment"
    auth = AUTH
    body = BY_ATTACHMENT
    answers = (
        Answer(Code.OK, ATTACHMENT, "the attachment, uploaded, with the size of the file the bucket holds"),
        UNSEEN,
        Answer(Code.PERMISSION_DENIED, STATUS, "a customer who did not start the upload"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "no file is at the upload URL yet"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.CompleteUpload", "attachment/service/service.go::Service.CompleteUpload", *TICKET_ACCESS,
              *SERVING)
    does = ("Marks an attachment uploaded once its file is in the bucket, and keeps the size of that file whatever size "
            "was declared. Completing again changes nothing the caller sees.")
    carries = actions.CompleteUpload


class GetDownloadUrl(Rpc):
    rpc = SERVICE + "GetDownloadUrl"
    host = "attachment"
    auth = AUTH
    body = BY_ATTACHMENT
    answers = (
        Answer(Code.OK, DOWNLOAD, "a URL that serves the file under its name, and the attachment"),
        UNSEEN,
        Answer(Code.FAILED_PRECONDITION, STATUS, "the upload is not complete"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the scan blocked the file"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.GetDownloadUrl", "attachment/service/service.go::Service.GetDownloadUrl", *TICKET_ACCESS,
              *SERVING)
    does = "Hands out a download URL for a completed attachment the scan found clean, to anyone who may see it."
    carries = actions.GetDownloadUrl


class ListAttachments(Rpc):
    rpc = SERVICE + "ListAttachments"
    host = "attachment"
    auth = AUTH
    body = LIST_ATTACHMENTS
    answers = (
        Answer(Code.OK, ATTACHMENTS, "the attachments, oldest first"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "neither an owner nor ids, or an owner kind the service does not know"),
        Answer(Code.PERMISSION_DENIED, STATUS, "a customer lists someone else's drafts"),
        Answer(Code.NOT_FOUND, STATUS, "a customer lists a ticket they may not read"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.ListAttachments", "attachment/service/service.go::Service.List", *TICKET_ACCESS, *SERVING)
    does = ("Lists the attachments of one ticket or draft, or the ones of the ids given that the caller may see. Ids "
            "win over an owner; an id that names nothing is left out.")
    carries = actions.ListAttachments


class DeleteAttachment(Rpc):
    rpc = SERVICE + "DeleteAttachment"
    host = "attachment"
    auth = AUTH
    body = BY_ATTACHMENT
    answers = (
        Answer(Code.OK, None, "the attachment and its file are gone"),
        UNSEEN,
        Answer(Code.PERMISSION_DENIED, STATUS, "a customer who did not upload it"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.DeleteAttachment", "attachment/service/service.go::Service.Delete", *TICKET_ACCESS, *SERVING)
    does = "Removes an attachment and its file. Its uploader and staff may; a customer who only sees it may not."
    carries = actions.DeleteAttachment


ALL = (StartUpload, CompleteUpload, GetDownloadUrl, ListAttachments, DeleteAttachment)
