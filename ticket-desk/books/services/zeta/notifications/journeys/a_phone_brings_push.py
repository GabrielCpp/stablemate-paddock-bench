from datetime import date

from ostler.book import Journey

from ..endpoints import ListUnread, RegisterDevice, UnregisterDevice
from ..fixtures import commented, page, phone_of
from ..model.cast import CASEY, DANA, SERVICE, STRANGER
from ..outside import ATicketIsCommentedOn


def _comment(body: str):
    return commented("TD-8701", "Printer jams on every job", customer="dana", by="alex", body=body, assignee="alex")


class APhoneBringsPush(Journey):
    """Dana registers her Android phone, and Alex's next comment on her ticket reaches her by push as well as by SMS.
    She moves the same phone to iOS, which keeps it registered. A Windows phone, a phone with no token and the service
    token are turned away, a caller with no token or a forged one can neither register nor remove a phone, and Casey
    cannot remove Dana's phone. Once Dana unregisters it, Alex's next comment reaches
    her by SMS and in the app only."""

    def steps(self, today: date):
        yield RegisterDevice(phone_of("dana"), by=DANA)
        yield ATicketIsCommentedOn(_comment("Can you send the error code?"))
        yield RegisterDevice(phone_of("dana", "ios", "2.5.0"), by=DANA)
        yield RegisterDevice(phone_of("dana", "windows"), by=DANA)
        yield RegisterDevice(phone_of("dana").but(push_token=""), by=DANA)
        yield RegisterDevice(phone_of("dana"), by=SERVICE)
        yield RegisterDevice(phone_of("dana"), by=None)
        yield UnregisterDevice(phone_of("dana"), by=CASEY)
        yield UnregisterDevice(phone_of("dana"), by=SERVICE)
        yield UnregisterDevice(phone_of("dana"), by=STRANGER)
        yield ATicketIsCommentedOn(_comment("A technician comes by at noon."))
        yield UnregisterDevice(phone_of("dana"), by=DANA)
        yield ATicketIsCommentedOn(_comment("The printer is fixed."))
        yield ListUnread(page(), by=DANA)
