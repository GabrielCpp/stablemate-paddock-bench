from datetime import date

from ostler.book import Journey

from ..endpoints import CompleteUpload, DeleteAttachment, GetDownloadUrl, ListAttachments, StartUpload
from ..fixtures import Listing, of_owner, of_ticket, on_ticket, stranger, too_big, upload
from ..model.cast import ALEX, CASEY, DANA, DANAS_TICKET
from ..outside import TheFileArrives


class WrongTurns(Journey):
    """Casey makes the mistakes a client can make. She names an owner the service does not know, sends a name that is
    only a folder, a size of nothing and one over 25 MB, a ticket with no id and Dana's ticket. She completes an upload
    before putting its file at the URL and asks for a link before completing it. She lists nothing at all, an owner kind
    nobody knows, and asks for an attachment nobody started. Last she calls with no token. Each is turned away with
    its reason, and the one attachment she started is as it was."""

    def steps(self, today: date):
        yield StartUpload(upload(owner_kind="comment"), by=CASEY)
        yield StartUpload(upload("photos/ "), by=CASEY)
        yield StartUpload(upload(size=0), by=CASEY)
        yield StartUpload(too_big(), by=CASEY)
        yield StartUpload(upload(owner_id=None), by=CASEY)
        yield StartUpload(on_ticket(DANAS_TICKET), by=CASEY)
        yield StartUpload(on_ticket(DANAS_TICKET, file_name="for-dana.png"), by=ALEX)
        pending = upload("screen-3.png")
        yield StartUpload(pending, by=CASEY)
        yield CompleteUpload(pending, by=CASEY)
        yield GetDownloadUrl(pending, by=CASEY)
        yield TheFileArrives(pending)
        yield GetDownloadUrl(pending, by=CASEY)
        yield ListAttachments(Listing(), by=CASEY)
        yield ListAttachments(Listing(owner_kind="ticket"), by=CASEY)
        yield ListAttachments(of_owner("comment", "TD-1"), by=CASEY)
        yield ListAttachments(of_ticket(DANAS_TICKET), by=CASEY)
        nobody = stranger()
        yield CompleteUpload(nobody, by=CASEY)
        yield GetDownloadUrl(nobody, by=ALEX)
        yield DeleteAttachment(nobody, by=ALEX)
        yield StartUpload(upload(), by=None)
        yield CompleteUpload(pending, by=None)
        yield GetDownloadUrl(pending, by=None)
        yield ListAttachments(of_ticket("TD-1"), by=None)
        yield DeleteAttachment(pending, by=None)
        yield DeleteAttachment(pending, by=DANA)
