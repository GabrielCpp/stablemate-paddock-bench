"""The event the scan hears. The bucket announces it when a file lands at an upload URL, and the service announces it
again when an upload is completed; the detail has the same form both times."""

from ostler.book import Event, Field, Int, Object, Str

BUCKET = Object("Bucket", name=Field(Str(), does="the attachments bucket"))
OBJECT = Object("S3Object", key=Field(Str(), does="the object key: the owner, the attachment's id and its file name"),
                size=Field(Int(), does="the bytes stored under the key"))


class ObjectCreated(Event):
    """A file is in the attachments bucket under an attachment's object key."""

    name = "Object Created"
    source = "zeta.attachment"
    detail = Object("S3ObjectCreated", bucket=Field(BUCKET), object=Field(OBJECT))


EVENTS = (ObjectCreated,)
