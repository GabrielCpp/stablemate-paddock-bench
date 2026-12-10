"""The messages the attachment service takes and answers, each declared once, under the proto's field names."""

from ostler.book import Bool, Enum, Field, Id, Int, List, Object, Str

from ..model.records import PRESIGNED, SCAN_STATUSES, STAMPED, AttachmentRecord, Owner, Person

ATTACHMENT_ID = Id(AttachmentRecord, Str())
OWNER_ID = Id(Owner, Str(), strangers="a ticket's id is the ticket service's, and a draft's owner is a person's subject")
PERSON = Id(Person, Str(), strangers="a person's subject comes from the identity provider")
OWNER_KIND = Str(classes={"another kind": "comment", "in capitals": "TICKET"})

ATTACHMENT = Object(
    "Attachment",
    id=Field(ATTACHMENT_ID, does="issued by the service, AT- and a counter"),
    owner_kind=Field(Str(), does="ticket or draft"),
    owner_id=Field(OWNER_ID, does="the ticket's id, or for a draft the person it belongs to"),
    file_name=Field(Str(), does="the last element of the name sent, trimmed"),
    content_type=Field(Str(), does="as sent, trimmed; application/octet-stream when none was sent"),
    size=Field(Int(), does="the size declared at the start, then the bytes the bucket holds once the upload is completed"),
    s3_key=Field(Str(), opaque="holds the id the service issued, which the model names by its own id; a journey checks its form"),
    scan_status=Field(Enum(SCAN_STATUSES), does="pending until the file lands, then the scan's verdict"),
    uploader_id=Field(PERSON, does="the person who started the upload"),
    uploaded=Field(Bool(), does="true once the uploader completed the upload"),
    created_at=Field(Str(format="date-time"), opaque=STAMPED),
)

STARTED = Object(
    "StartUploadResponse",
    attachment=Field(ATTACHMENT),
    upload_url=Field(Str(), opaque=PRESIGNED + " to put the file at, signed for fifteen minutes"),
)

DOWNLOAD = Object(
    "GetDownloadUrlResponse",
    url=Field(Str(), opaque=PRESIGNED + " that serves the file under its name, signed for fifteen minutes"),
    attachment=Field(ATTACHMENT),
)

ATTACHMENTS = Object(
    "ListAttachmentsResponse",
    attachments=Field(List(ATTACHMENT), does="oldest first"),
)

START_UPLOAD = Object(
    "StartUploadRequest",
    owner_kind=Field(OWNER_KIND, does="ticket or draft"),
    owner_id=Field(OWNER_ID, required=False,
                   does="the ticket to attach to; for a draft, the person it belongs to, the caller when left out"),
    file_name=Field(Str(classes={"a path": "photos/2026/screen.png", "a windows path": "C:\\Users\\casey\\screen.png",
                                 "a folder and a space": "photos/ ", "an executable": "setup.exe"}),
                    does="a path is cut to its last element and surrounding spaces are trimmed"),
    content_type=Field(Str(classes={"an executable type": "application/x-msdownload",
                                    "with parameters": "text/plain; charset=utf-8"}),
                       required=False, does="application/octet-stream when left out"),
    size=Field(Int(), does="the bytes the uploader means to send, from 1 to 25 MB"),
)

BY_ATTACHMENT = Object("AttachmentRequest", attachment_id=Field(ATTACHMENT_ID, does="the attachment's id"))

LIST_ATTACHMENTS = Object(
    "ListAttachmentsRequest",
    owner_kind=Field(OWNER_KIND, required=False, does="ticket or draft, read only with owner_id and when no ids are given"),
    owner_id=Field(OWNER_ID, required=False, does="the ticket's id or the draft's owner, read only when no ids are given"),
    ids=Field(List(ATTACHMENT_ID), required=False, does="when given, the owner is not read: the ones of these the caller may see"),
)
