"""An attachment as a caller names it. `upload` is the base factory; every other function fills one thing in and passes
the rest through. The same fixture follows the attachment through every later call, which sends its `attachment_id`:
the service issues the id when the upload starts, and the surface learns it from that answer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable
from uuid import uuid4

from ostler.book import Actor, Fixture

from ..model.cast import CASEYS_TICKET, is_staff
from ..model.records import DRAFT, MAX_SIZE, TICKET


@dataclass(eq=False)
class Upload(Fixture):
    owner_kind: str | None = None
    owner_id: str | None = None
    file_name: str | None = None
    content_type: str | None = None
    size: int | None = None
    sent: int | None = None
    attachment_id: str | None = None

    @property
    def id(self) -> str | None:
        return self.attachment_id

    @id.setter
    def id(self, value: str | None) -> None:
        self.attachment_id = value

    @property
    def bytes_sent(self) -> int:
        """What the uploader puts at the upload URL: as many bytes as declared, unless the fixture says otherwise."""
        return self.sent if self.sent is not None else (self.size or 0)

    def __str__(self) -> str:
        return f"{self.file_name or '(no name)'} on {self.owner_kind or '?'} {self.owner_id or ''}".rstrip()

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable["Upload"]:
        """A new upload on Casey's ticket, an installer, and each attachment the state keeps."""
        yield upload()
        yield executable()
        if is_staff(by):
            yield draft(owner_id="scratch")
        for kept in state.attachments:
            yield cls.of(kept)


def upload(file_name: str = "screen.png", **fields: Any) -> Upload:
    """A picture Casey attaches to her own ticket."""
    fields.setdefault("owner_kind", TICKET)
    fields.setdefault("owner_id", CASEYS_TICKET)
    fields.setdefault("content_type", "image/png")
    fields.setdefault("size", 2048)
    return Upload(file_name=file_name, **fields)


def on_ticket(ticket_id: str, **fields: Any) -> Upload:
    return upload(owner_id=ticket_id, **fields)


def draft(**fields: Any) -> Upload:
    """A file for a ticket not written yet. With no owner the draft is the caller's own."""
    return upload(owner_kind=DRAFT, owner_id=fields.pop("owner_id", None), **fields)


def executable(file_name: str = "setup.exe", **fields: Any) -> Upload:
    fields.setdefault("content_type", "application/x-msdownload")
    return upload(file_name, **fields)


def typed(content_type: str, **fields: Any) -> Upload:
    return upload(content_type=content_type, **fields)


def sending(sent: int, **fields: Any) -> Upload:
    """An upload whose uploader puts another number of bytes at the URL than they declared."""
    return upload(sent=sent, **fields)


def too_big(**fields: Any) -> Upload:
    return upload(size=MAX_SIZE + 1, **fields)


def stranger(**fields: Any) -> Upload:
    """An attachment nobody started: an id the service never issued."""
    return upload(attachment_id=f"AT-{uuid4().hex[:12]}", **fields)
