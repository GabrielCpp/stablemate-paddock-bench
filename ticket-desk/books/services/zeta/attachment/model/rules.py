"""Why the attachment service says no. Each message is the one the service sends, word for word; a message that quotes
the request names its field in braces. A rule reads the request (`a`), the state (`s`) and the caller (`by`)."""

from __future__ import annotations

from ostler.book import Actor, Code, Rule

from ..fixtures import Listing, Upload
from .cast import is_staff, reads_ticket
from .records import DRAFT, MAX_SIZE, OWNER_KINDS, TICKET, AttachmentRecord, clean_file_name
from .state import Desk


def can_see(by: Actor | None, a: AttachmentRecord) -> bool:
    """Staff see every attachment, an uploader sees their own, and anyone who may read a ticket sees what is attached
    to it. A draft is seen by its uploader and by staff only."""
    if by is None:
        return False
    if is_staff(by) or a.uploader_id == by.handle:
        return True
    return a.owner_kind == TICKET and reads_ticket(by, a.owner_id)


def _held(a: Upload, s: Desk) -> AttachmentRecord | None:
    return s.attachments.get(a.attachment_id or "")


def _unseen(a: Upload, s: Desk, by: Actor | None) -> bool:
    held = _held(a, s)
    return held is None or not can_see(by, held)


def _draft_owner(a: Upload, by: Actor | None) -> str:
    return a.owner_id or (by.handle if by is not None else "")


owner_kind_unknown = Rule[Upload, Desk](
    'owner_kind must be "ticket" or "draft"', lambda a, s, by: (a.owner_kind or "") not in OWNER_KINDS, Code.INVALID_ARGUMENT)
file_name_required = Rule[Upload, Desk](
    "file_name is required", lambda a, s, by: clean_file_name(a.file_name) == "", Code.INVALID_ARGUMENT,
    why="The service keeps only the last element of the path a browser sends, so a name that is blank or only a folder "
        "leaves nothing to call the file.")
size_out_of_range = Rule[Upload, Desk](
    "size must be between 1 byte and 25 MB", lambda a, s, by: not 0 < (a.size or 0) <= MAX_SIZE, Code.INVALID_ARGUMENT,
    why="A desk takes screenshots and logs, not archives: an upload declares its size first and anything over 25 MB is "
        "turned away before a URL is handed out.")
draft_of_someone_else = Rule[Upload, Desk](
    "a draft belongs to the person writing it",
    lambda a, s, by: a.owner_kind == DRAFT and _draft_owner(a, by) != (by.handle if by else "") and not is_staff(by),
    Code.PERMISSION_DENIED,
    why="A draft holds the files of a ticket its writer has not sent yet, so only that writer, or staff, attaches to it.")
ticket_owner_required = Rule[Upload, Desk](
    "owner_id is required", lambda a, s, by: a.owner_kind == TICKET and not a.owner_id, Code.INVALID_ARGUMENT)
ticket_not_found = Rule[Upload, Desk](
    "ticket {owner_id} not found",
    lambda a, s, by: a.owner_kind == TICKET and bool(a.owner_id) and not is_staff(by) and not reads_ticket(by, a.owner_id or ""),
    Code.NOT_FOUND,
    why="A customer attaches only to a ticket they may read. A ticket they may not read is reported as missing, so its "
        "existence is not given away.")

attachment_not_found = Rule[Upload, Desk](
    "attachment {attachment_id} not found", _unseen, Code.NOT_FOUND,
    why="An attachment the caller may not see answers as if it did not exist, so its id gives nothing away.")
only_the_uploader_completes = Rule[Upload, Desk](
    "only the uploader completes an upload",
    lambda a, s, by: not is_staff(by) and (_held(a, s) is not None and _held(a, s).uploader_id != (by.handle if by else "")),
    Code.PERMISSION_DENIED,
    why="Completing says the file at the URL is the one meant. Only the person who put it there, or staff, can say so.")
nothing_uploaded_yet = Rule[Upload, Desk](
    "no file has been uploaded to the URL yet", lambda a, s, by: (_held(a, s) is not None and _held(a, s).sent is None),
    Code.FAILED_PRECONDITION,
    why="The service reads the size of the file it was given, so an upload with no file behind its URL cannot finish.")
upload_not_complete = Rule[Upload, Desk](
    "the upload of {attachment_id} is not complete", lambda a, s, by: (_held(a, s) is not None and not _held(a, s).uploaded),
    Code.FAILED_PRECONDITION,
    why="A file is handed out only once its uploader said it is the one meant.")
blocked_by_the_scan = Rule[Upload, Desk](
    "{file_name} was blocked by the scan",
    lambda a, s, by: (_held(a, s) is not None and _held(a, s).scan_status == "SCAN_STATUS_BLOCKED"),
    Code.PERMISSION_DENIED,
    why="An executable is never handed to anyone, staff included: the scan's verdict stands for every caller.")
only_the_uploader_or_staff_deletes = Rule[Upload, Desk](
    "only the uploader or an agent deletes an attachment",
    lambda a, s, by: not is_staff(by) and (_held(a, s) is not None and _held(a, s).uploader_id != (by.handle if by else "")),
    Code.PERMISSION_DENIED,
    why="A customer may see a file an agent attached to their ticket, but only its uploader or staff removes it.")

no_owner_and_no_ids = Rule[Listing, Desk](
    "give an owner or a list of ids", lambda a, s, by: not a.ids and not (a.owner_kind and a.owner_id), Code.INVALID_ARGUMENT,
    why="Nobody lists every attachment: a caller names the owner or the attachments they hold.")
listing_kind_unknown = Rule[Listing, Desk](
    'unknown owner_kind "{owner_kind}"', lambda a, s, by: not a.ids and (a.owner_kind or "") not in OWNER_KINDS,
    Code.INVALID_ARGUMENT)
listing_someone_elses_drafts = Rule[Listing, Desk](
    "a draft belongs to the person writing it",
    lambda a, s, by: not a.ids and a.owner_kind == DRAFT and not is_staff(by) and a.owner_id != (by.handle if by else ""),
    Code.PERMISSION_DENIED)
listing_unread_ticket = Rule[Listing, Desk](
    "ticket {owner_id} not found",
    lambda a, s, by: not a.ids and a.owner_kind == TICKET and not is_staff(by) and not reads_ticket(by, a.owner_id or ""),
    Code.NOT_FOUND)

START = (owner_kind_unknown, file_name_required, size_out_of_range, draft_of_someone_else, ticket_owner_required,
         ticket_not_found)
COMPLETE = (attachment_not_found, only_the_uploader_completes, nothing_uploaded_yet)
DOWNLOAD = (attachment_not_found, upload_not_complete, blocked_by_the_scan)
LIST = (no_owner_and_no_ids, listing_kind_unknown, listing_someone_elses_drafts, listing_unread_ticket)
DELETE = (attachment_not_found, only_the_uploader_or_staff_deletes)
