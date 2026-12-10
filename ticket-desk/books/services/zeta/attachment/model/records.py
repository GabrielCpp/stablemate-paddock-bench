"""What the attachment service keeps for one file, and what a caller is shown.

An attachment is started, then its file reaches the bucket, then the uploader completes it. The scan judges the file as
soon as the bucket announces it, so a file that has arrived already carries its verdict. A record whose file has not
arrived is `started`; one whose file has arrived but whose upload nobody completed is `sent`; a completed one is
`clean` or `blocked` by the scan's verdict."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

PENDING = "SCAN_STATUS_PENDING"
CLEAN = "SCAN_STATUS_CLEAN"
BLOCKED = "SCAN_STATUS_BLOCKED"
SCAN_STATUSES = (PENDING, CLEAN, BLOCKED)

TICKET = "ticket"
DRAFT = "draft"
OWNER_KINDS = (TICKET, DRAFT)

MAX_SIZE = 25 << 20
DEFAULT_CONTENT_TYPE = "application/octet-stream"

BLOCKED_SUFFIXES = (".exe", ".bat", ".ps1")
EXECUTABLE_TYPES = frozenset({
    "application/x-msdownload",
    "application/x-msdos-program",
    "application/x-executable",
    "application/x-sh",
    "application/vnd.microsoft.portable-executable",
})

STAMPED = "stamped by the service's clock"
PRESIGNED = "a presigned URL to the bucket"


def go_base(path: str) -> str:
    """The last element of a slash path, as Go's `path.Base` reads it."""
    if path == "":
        return "."
    path = path.rstrip("/")
    if path == "":
        return "/"
    return path.rsplit("/", 1)[-1]


def clean_file_name(name: str | None) -> str:
    """The name the service keeps: the last element of the path the caller sent, backslashes read as slashes, with
    surrounding spaces trimmed. A name that is only a directory keeps nothing."""
    kept = go_base((name or "").replace("\\", "/")).strip()
    return "" if kept in (".", "/") else kept


def verdict(file_name: str, content_type: str) -> str:
    """The scan blocks a file whose name ends in an executable suffix, or whose content type names an executable, in any
    case. Every other file is clean. The bytes themselves are never judged."""
    if file_name.lower().endswith(BLOCKED_SUFFIXES):
        return BLOCKED
    base = content_type.lower().split(";", 1)[0].strip()
    return BLOCKED if base in EXECUTABLE_TYPES else CLEAN


def object_key(owner_kind: str, owner_id: str, attachment_id: str, file_name: str) -> str:
    return f"{owner_kind}-{owner_id}/{attachment_id}/{file_name}"


class Person:
    """An account of the identity provider, named by its subject. The user service keeps it; this book only types it."""


class Owner:
    """What an attachment hangs on: a ticket the ticket service issued, or for a draft the person writing it."""


@dataclass(frozen=True)
class AttachmentRecord:
    """One attachment. `sent` is how many bytes the uploader put at the upload URL, None while nothing arrived: the
    service reads it only when the upload is completed, and keeps it then as `size`."""

    source: ClassVar[tuple[str, ...]] = (
        "attachment/domain/attachment.go::Attachment",
        "attachment/domain/attachment.go::Attachment.Reindex",
        "attachment/domain/attachment.go::AttachmentPK",
        "attachment/domain/attachment.go::OwnerKey",
        "attachment/domain/attachment.go::KeyIndex",
        "attachment/store/store.go::Spec",
        "attachment/store/store.go::New",
        "attachment/store/store.go::Store.Exists",
        "attachment/store/store.go::Store.All",
        "attachment/app/seed.go::Container.Seed",
        "attachment/app/commands.go::NewRootCmd",
    )
    owned_by: ClassVar[str] = "uploader_id"

    id: str
    owner_kind: str
    owner_id: str
    file_name: str
    content_type: str
    size: int
    s3_key: str
    scan_status: str
    uploader_id: str
    uploaded: bool
    created_at: str = STAMPED
    sent: int | None = None

    @property
    def attachment_id(self) -> str:
        return self.id

    @property
    def scene(self) -> str:
        if self.uploaded:
            return "blocked" if self.scan_status == BLOCKED else "clean"
        return "sent" if self.sent is not None else "started"

    def __str__(self) -> str:
        return f"{self.file_name} on {self.owner_kind} {self.owner_id} by {self.uploader_id} [{self.scene}]"


@dataclass(frozen=True)
class Started:
    """What StartUpload answers: the new attachment and the URL the uploader puts the file at."""

    attachment: AttachmentRecord
    upload_url: str = PRESIGNED


@dataclass(frozen=True)
class Download:
    """What GetDownloadUrl answers: a URL that serves the file under its name, and the attachment."""

    attachment: AttachmentRecord
    url: str = PRESIGNED


@dataclass(frozen=True)
class AttachmentList:
    attachments: tuple[AttachmentRecord, ...]
