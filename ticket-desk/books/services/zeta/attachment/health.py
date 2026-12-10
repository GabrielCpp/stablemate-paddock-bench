from datetime import date

from ostler.book import Journey

from .endpoints import CompleteUpload, GetDownloadUrl, StartUpload
from .fixtures import upload
from .model.cast import CASEY
from .outside import TheFileArrives


class TheDeskAnswers(Journey):
    """What every other journey stands on, read before any of them runs. Casey attaches a note to her own ticket, so
    the identity provider, the user service and the ticket service answer for her. She puts the file at its URL, the
    scan judges it, she completes the upload and gets a link: the bucket, the bus and the scan all work."""

    def steps(self, today: date):
        note = upload("health-check.txt", content_type="text/plain", size=12)
        yield StartUpload(note, by=CASEY)
        yield TheFileArrives(note)
        yield CompleteUpload(note, by=CASEY)
        yield GetDownloadUrl(note, by=CASEY)
