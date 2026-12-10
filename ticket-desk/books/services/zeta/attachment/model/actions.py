"""What the attachment service does. Each action says what it accepts, the rules it checks in the order the service
checks them, and what it reduces to on the state."""

from __future__ import annotations

from dataclasses import replace
from typing import Any
from uuid import uuid4

from ostler.book import Action, Actor, Create, Delete, Show, Transaction, Update

from ..events import ObjectCreated
from ..fixtures import Listing, Upload
from . import rules
from .records import (DEFAULT_CONTENT_TYPE, DRAFT, PENDING, AttachmentList, AttachmentRecord, Download, Started, clean_file_name,
                      object_key, verdict)
from .state import Desk

SERVICE = "attachment/service/service.go::"
SERVER = "attachment/server/server.go::"
STORE = "attachment/store/store.go::"
OBJECTS = "attachment/store/objects.go::"
DOMAIN = "attachment/domain/attachment.go::"


def _held(a: Upload, s: Desk) -> AttachmentRecord:
    return s.attachments[a.attachment_id or ""]


class StartUpload(Action[Upload, Desk]):
    """The caller announces a file: the service keeps a pending attachment under a new id and hands back a URL to put
    the file at."""

    accept = Upload
    rules = rules.START
    source = (SERVICE + "Service.StartUpload", DOMAIN + "ValidOwnerKind", DOMAIN + "CleanFileName", DOMAIN + "ObjectKey",
              STORE + "Store.NextID", STORE + "Store.Create", STORE + "Store.Get", OBJECTS + "Objects.PresignPut")

    @staticmethod
    def reduce(a: Upload, s: Desk, by: Actor | None) -> Transaction:
        model_id = f"AT-{uuid4()}"
        a.set(attachment_id=model_id)
        owner_kind = a.owner_kind or ""
        owner_id = a.owner_id or ""
        if owner_kind == DRAFT and not owner_id:
            owner_id = by.handle if by is not None else ""
        name = clean_file_name(a.file_name)
        content_type = (a.content_type or "").strip() or DEFAULT_CONTENT_TYPE
        made = AttachmentRecord(
            id=model_id, owner_kind=owner_kind, owner_id=owner_id, file_name=name, content_type=content_type,
            size=a.size or 0, s3_key=object_key(owner_kind, owner_id, model_id, name), scan_status=PENDING,
            uploader_id=by.handle if by is not None else "", uploaded=False)
        return Transaction(Create(s.attachments, made), says=(Started(made),))


class FileArrives(Action[Upload, Desk]):
    """The uploader's file lands at the upload URL. The bucket announces it and the scan judges a pending attachment
    by its file name and content type; an attachment already judged keeps its verdict. A file put at the URL of an
    attachment that is gone changes nothing the service keeps."""

    accept = Upload
    source = ("attachment/handlers/scan.go::Scan.Handle", "attachment/handlers/scan.go::Scan.Run",
              "attachment/handlers/scan.go::NewScan", SERVICE + "Service.Scan", DOMAIN + "Verdict",
              STORE + "Store.ByKey", STORE + "Store.MarkScanned", OBJECTS + "Objects.Peek",
              "attachment/store/missing.go::IsMissing", "attachment/app/container.go::Container.ScanRunner")

    @staticmethod
    def reduce(a: Upload, s: Desk, by: Actor | None) -> Transaction:
        held = s.attachments.get(a.attachment_id or "")
        if held is None:
            return Transaction()
        judged = verdict(held.file_name, held.content_type) if held.scan_status == PENDING else held.scan_status
        return Transaction(Update(s.attachments, held.id, replace(held, sent=a.bytes_sent, scan_status=judged)))


class CompleteUpload(Action[Upload, Desk]):
    """The uploader says the file at the URL is the one meant. The service keeps the size of the file it holds, marks
    the attachment uploaded and announces the file to the scan, which leaves a judged attachment as it is."""

    accept = Upload
    rules = rules.COMPLETE
    emits = (ObjectCreated,)
    source = (SERVICE + "Service.CompleteUpload", SERVICE + "Service.load", SERVICE + "Service.canSee",
              OBJECTS + "Objects.Size", "attachment/store/missing.go::IsMissing", STORE + "Store.MarkUploaded",
              STORE + "Store.Get")

    @staticmethod
    def reduce(a: Upload, s: Desk, by: Actor | None) -> Transaction:
        held = _held(a, s)
        return Transaction(Update(s.attachments, held.id, replace(held, uploaded=True, size=held.sent or 0)))

    @staticmethod
    def announces(event: Any, a: Upload, s: Desk, by: Actor | None) -> dict[str, Any] | None:
        """The attachments bucket and the bytes the completed attachment holds."""
        held = _held(a, s)
        return {"bucket": {"name": "attachments"}, "object": {"size": held.size}}


class GetDownloadUrl(Action[Upload, Desk]):
    """A URL that serves a completed, clean file under its own name."""

    accept = Upload
    rules = rules.DOWNLOAD
    source = (SERVICE + "Service.GetDownloadUrl", SERVICE + "Service.load", SERVICE + "Service.canSee",
              OBJECTS + "Objects.PresignGet")

    @staticmethod
    def reduce(a: Upload, s: Desk, by: Actor | None) -> Show:
        return Show(Download(_held(a, s)))


class ListAttachments(Action[Listing, Desk]):
    """The attachments of one owner, or the ones of the ids given that the caller may see, oldest first. Ids that name
    nothing, or an attachment the caller may not see, are left out without a word."""

    accept = Listing
    rules = rules.LIST
    source = (SERVICE + "Service.List", SERVICE + "Service.ownerAccess", SERVICE + "Service.canSee",
              STORE + "Store.ByOwner", STORE + "Store.Get")

    @staticmethod
    def reduce(a: Listing, s: Desk, by: Actor | None) -> Show:
        if a.ids:
            wanted = set(a.ids)
            kept = [x for x in s.attachments if x.id in wanted and rules.can_see(by, x)]
        else:
            kept = [x for x in s.attachments if x.owner_kind == a.owner_kind and x.owner_id == a.owner_id]
        return Show(AttachmentList(tuple(kept)))


class DeleteAttachment(Action[Upload, Desk]):
    """The uploader, or staff, removes an attachment and its file. Its id never answers again."""

    accept = Upload
    rules = rules.DELETE
    source = (SERVICE + "Service.Delete", SERVICE + "Service.load", SERVICE + "Service.canSee", OBJECTS + "Objects.Delete",
              STORE + "Store.Delete")

    @staticmethod
    def reduce(a: Upload, s: Desk, by: Actor | None) -> Transaction:
        return Transaction(Delete(s.attachments, _held(a, s).id))

