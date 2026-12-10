"""The lifecycle of one attachment Casey puts on her own ticket. Each scene names how a reader tells it apart and the
calls that reach it; each column aims one call at the attachment there, by the uploader, by an agent or by Dana, a
customer who may not read Casey's ticket."""

from __future__ import annotations

from datetime import date
from typing import Callable

from ostler.book import Axes, Impossible, Scene

from ..endpoints import CompleteUpload, DeleteAttachment, GetDownloadUrl, ListAttachments, StartUpload
from ..fixtures import Upload, by_ids, executable, upload
from ..outside import TheFileArrives
from .cast import ALEX, CASEY, DANA
from .records import AttachmentRecord
from .state import Desk

TODAY = date(2026, 11, 19)
PICTURE = "screen.png"


def attachment_of(model: Desk) -> AttachmentRecord | None:
    """The attachment the scene is about: the first one kept."""
    return next(iter(model.attachments), None)


def _on_it(build: Callable[[Upload], object]) -> Callable[[Desk], object]:
    def aim(model: Desk) -> object:
        held = attachment_of(model)
        return build(Upload.of(held)) if held else Impossible("no attachment is kept to aim at")

    return aim


def _started(file: Callable[[], Upload]):
    def reach(today: date):
        yield StartUpload(file(), by=CASEY)

    return reach


def _sent(file: Callable[[], Upload]):
    def reach(today: date):
        made = file()
        yield StartUpload(made, by=CASEY)
        yield TheFileArrives(made)

    return reach


def _completed(file: Callable[[], Upload]):
    def reach(today: date):
        made = file()
        yield StartUpload(made, by=CASEY)
        yield TheFileArrives(made)
        yield CompleteUpload(made, by=CASEY)

    return reach


SCENES = (
    Scene("(none)", "no attachment is kept", lambda today: ()),
    Scene("started", f"{PICTURE!r} is pending on Casey's ticket and no file is at its URL", _started(upload)),
    Scene("sent", f"{PICTURE!r} has its file at the URL and its verdict, and nobody completed it", _sent(upload)),
    Scene("clean", f"{PICTURE!r} is completed and the scan found it clean", _completed(upload)),
    Scene("blocked", "'setup.exe' is completed and the scan blocked it", _completed(executable)),
)

ACTIONS: dict[str, Callable[[Desk], object]] = {
    "start": lambda m: StartUpload(upload(), by=CASEY),
    "on: the file arrives": _on_it(lambda a: TheFileArrives(a)),
    "complete, by the uploader": _on_it(lambda a: CompleteUpload(a, by=CASEY)),
    "complete, by an agent": _on_it(lambda a: CompleteUpload(a, by=ALEX)),
    "complete, by another customer": _on_it(lambda a: CompleteUpload(a, by=DANA)),
    "download, by the uploader": _on_it(lambda a: GetDownloadUrl(a, by=CASEY)),
    "download, by an agent": _on_it(lambda a: GetDownloadUrl(a, by=ALEX)),
    "download, by another customer": _on_it(lambda a: GetDownloadUrl(a, by=DANA)),
    "list by id, by the uploader": _on_it(lambda a: ListAttachments(by_ids(a), by=CASEY)),
    "list by id, by another customer": _on_it(lambda a: ListAttachments(by_ids(a), by=DANA)),
    "delete, by another customer": _on_it(lambda a: DeleteAttachment(a, by=DANA)),
    "delete, by the uploader": _on_it(lambda a: DeleteAttachment(a, by=CASEY)),
    "delete, by an agent": _on_it(lambda a: DeleteAttachment(a, by=ALEX)),
}


def scene_of(model: Desk) -> str:
    held = attachment_of(model)
    return held.scene if held else "(none)"


MATRICES = (
    Axes[Desk]("attachment", TODAY, SCENES, ACTIONS, scene_of,
               state_of=lambda m, a: a.scene if isinstance(a, AttachmentRecord) else "(none)",
               entities=lambda m: m.attachments),
)
