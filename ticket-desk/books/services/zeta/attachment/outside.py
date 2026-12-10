"""What happens to the service between two of its calls: the uploader's browser puts the file at the upload URL. The
bucket announces the file and the scan judges it, so the record changes with no call of the service's own."""

from ostler.book import Arrange

from .events import ObjectCreated
from .fixtures import Upload
from .model import actions


class TheFileArrives(Arrange[Upload]):
    does = ("The uploader puts the file's bytes at the URL StartUpload handed out. The bucket announces the file and "
            "the scan judges a pending attachment by its name and content type.")
    carries = actions.FileArrives
    heard = ObjectCreated
    reads = ("object.key",)
    source = ("attachment/handlers/scan.go::Scan.Handle", "attachment/service/service.go::Service.Scan")


OUTSIDE = (TheFileArrives,)
