from datetime import date

from ostler.book import Journey

from ..endpoints import CompleteUpload, DeleteAttachment, GetDownloadUrl, ListAttachments, StartUpload
from ..fixtures import by_ids, draft, upload
from ..model.cast import ALEX, CASEY, DANA
from ..outside import TheFileArrives


class AnAgentTidiesATicket(Journey):
    """Alex, the agent, adds a driver to Casey's ticket and starts a note in a scratch draft of his own. Casey sees the
    driver because the ticket is hers, and fetches it, but may neither complete Alex's upload nor delete it. Casey
    started a log and forgot to finish it; Alex completes it for her, then removes a duplicate she sent. Dana, who may
    not read Casey's ticket, can neither complete nor delete anything there: for her none of it exists."""

    def steps(self, today: date):
        driver = upload("dock-driver.zip", content_type="application/zip", size=5000)
        yield StartUpload(driver, by=ALEX)
        yield TheFileArrives(driver)
        yield CompleteUpload(driver, by=CASEY)
        yield CompleteUpload(driver, by=ALEX)
        yield GetDownloadUrl(driver, by=CASEY)
        yield DeleteAttachment(driver, by=CASEY)
        scratch = draft(owner_id="desk-scratch", file_name="notes.txt", content_type="text/plain", size=40)
        yield StartUpload(scratch, by=ALEX)
        yield GetDownloadUrl(scratch, by=CASEY)
        log = upload("dock.log", content_type="text/plain", size=700)
        duplicate = upload("dock (1).log", content_type="text/plain", size=700)
        yield StartUpload(log, by=CASEY)
        yield StartUpload(duplicate, by=CASEY)
        yield TheFileArrives(log)
        yield CompleteUpload(log, by=DANA)
        yield CompleteUpload(log, by=ALEX)
        yield DeleteAttachment(duplicate, by=DANA)
        yield DeleteAttachment(duplicate, by=ALEX)
        yield ListAttachments(by_ids(driver, log, duplicate, scratch), by=CASEY)
        yield ListAttachments(by_ids(driver, log, duplicate, scratch), by=ALEX)
