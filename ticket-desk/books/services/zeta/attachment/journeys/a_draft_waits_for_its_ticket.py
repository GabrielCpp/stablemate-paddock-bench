from datetime import date

from ostler.book import Journey

from ..endpoints import CompleteUpload, GetDownloadUrl, ListAttachments, StartUpload
from ..fixtures import by_ids, draft, drafts_of, of_ticket, on_ticket
from ..model.cast import ALEX, CASEY, DANA, DANAS_TICKET
from ..outside import TheFileArrives


class ADraftWaitsForItsTicket(Journey):
    """Dana is still writing a ticket about the finance share and attaches the error she sees to her draft, which is
    hers without saying so. She cannot slip a file into Casey's drafts, nor read them. Alex, the agent, sees her draft
    file and can fetch it. Casey cannot. Dana also attaches the path of the share to the ticket she already opened, and lists
    what that ticket holds; Casey may not list Dana's ticket at all."""

    def steps(self, today: date):
        error = draft(file_name="finance-share-error.png", size=900)
        yield StartUpload(error, by=DANA)
        yield TheFileArrives(error)
        yield CompleteUpload(error, by=DANA)
        yield StartUpload(draft(owner_id="casey", file_name="not-mine.png"), by=DANA)
        yield ListAttachments(drafts_of("casey"), by=DANA)
        yield ListAttachments(by_ids(error), by=DANA)
        yield GetDownloadUrl(error, by=ALEX)
        yield GetDownloadUrl(error, by=CASEY)
        yield ListAttachments(by_ids(error), by=CASEY)
        share = on_ticket(DANAS_TICKET, file_name="share-path.txt", content_type="text/plain", size=60)
        yield StartUpload(share, by=DANA)
        yield ListAttachments(of_ticket(DANAS_TICKET), by=DANA)
        yield ListAttachments(of_ticket(DANAS_TICKET), by=CASEY)
