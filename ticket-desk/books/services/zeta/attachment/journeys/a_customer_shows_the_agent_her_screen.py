from datetime import date

from ostler.book import Journey, Relates

from ..endpoints import CompleteUpload, GetDownloadUrl, ListAttachments, StartUpload
from ..fixtures import by_ids, sending, upload
from ..model.cast import ALEX, CASEY, DANA
from ..outside import TheFileArrives


def keyed_by_owner_id_and_name(started) -> str | None:
    made = started.body["attachment"]
    want = f"{made['owner_kind']}-{made['owner_id']}/{made['id']}/{made['file_name']}"
    return None if made["s3_key"] == want else f"the object key is {made['s3_key']!r}, not {want!r}"


class ACustomerShowsTheAgentHerScreen(Journey):
    """Casey's laptop will not boot, so she attaches a photo of the screen to her ticket. Her phone sends it from a
    folder, and the service keeps only the file's name, under a key made of the ticket, the attachment and that name.
    The photo turns out larger than her phone first said; once she completes the upload the service keeps the size of
    the file it holds. The scan finds it clean, so Casey and Alex, the agent, both get a link to it, and listing it by
    its id shows it to her. Dana, another customer, cannot reach it at all."""

    def steps(self, today: date):
        photo = sending(4096, file_name="DCIM\\Camera/screen 2.png ", size=1500)
        started = StartUpload(photo, by=CASEY)
        yield started
        yield Relates("the object key is the owner, the attachment's id and the file name", (started,),
                      keyed_by_owner_id_and_name)
        yield TheFileArrives(photo)
        yield CompleteUpload(photo, by=CASEY)
        yield GetDownloadUrl(photo, by=CASEY)
        yield GetDownloadUrl(photo, by=ALEX)
        yield ListAttachments(by_ids(photo), by=CASEY)
        yield GetDownloadUrl(photo, by=DANA)
        yield ListAttachments(by_ids(photo), by=DANA)
        log = upload("boot.log", content_type=" text/plain; charset=utf-8 ", size=300)
        yield StartUpload(log, by=CASEY)
        yield TheFileArrives(log)
        yield CompleteUpload(log, by=CASEY)
        yield CompleteUpload(log, by=CASEY)
        yield ListAttachments(by_ids(log, photo), by=ALEX)
