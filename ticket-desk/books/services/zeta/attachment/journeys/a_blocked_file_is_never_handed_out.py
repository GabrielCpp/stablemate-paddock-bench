from datetime import date

from ostler.book import Journey

from ..endpoints import CompleteUpload, DeleteAttachment, GetDownloadUrl, ListAttachments, StartUpload
from ..fixtures import by_ids, executable, typed, upload
from ..model.cast import ALEX, CASEY
from ..outside import TheFileArrives


class ABlockedFileIsNeverHandedOut(Journey):
    """Casey attaches the installer that broke her laptop, a script she was told to run, and a tool whose name looks
    harmless but whose type says it is a Windows program. The scan blocks all three by their names or their types,
    whatever the case of the letters. Nobody gets a link to a blocked file, not even Alex, the agent, though both still
    see it listed. Casey removes the installer; it is gone for everyone."""

    def steps(self, today: date):
        installer = executable("Setup.EXE", content_type="application/octet-stream")
        script = upload("fix-boot.ps1", content_type="text/plain", size=800)
        tool = typed("Application/X-MSDownload; version=2", file_name="tool.bin")
        for file in (installer, script, tool):
            yield StartUpload(file, by=CASEY)
            yield TheFileArrives(file)
            yield CompleteUpload(file, by=CASEY)
        yield GetDownloadUrl(installer, by=CASEY)
        yield GetDownloadUrl(installer, by=ALEX)
        yield GetDownloadUrl(script, by=ALEX)
        yield GetDownloadUrl(tool, by=CASEY)
        yield ListAttachments(by_ids(installer, script, tool), by=ALEX)
        yield DeleteAttachment(installer, by=CASEY)
        yield GetDownloadUrl(installer, by=ALEX)
        yield ListAttachments(by_ids(installer, script, tool), by=CASEY)
