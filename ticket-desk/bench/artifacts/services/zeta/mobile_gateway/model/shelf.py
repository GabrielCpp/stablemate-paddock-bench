from enum import StrEnum

from ostler.servicebook import Field, Opaque, Record, State
from services.zeta.infra.storage import ArticlesTable, AssetsTable, AttachmentsTable


class Article(Record):
    """One page of the help centre."""

    id = Opaque(why="the service counts them")
    title = Field(str)


class Attachment(Record):
    """A photo or a file somebody sends with a ticket."""

    id = Opaque(why="the service counts them")
    fileName = Field(str)


class Device(Record):
    """Something the company lent a person."""

    id = Opaque(why="the service counts them")
    tag = Field(str)


class StoredArticles(State[Article, ArticlesTable]):
    """Every page of the help centre."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"


class StoredAttachments(State[Attachment, AttachmentsTable]):
    """Every file somebody sent or promised."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"


class StoredDevices(State[Device, AssetsTable]):
    """Every device of the company."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"
