from enum import StrEnum

from ostler.servicebook import InMemory, State
from services.event_viewer.infra.programs.resource import ViewerApi
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys


class SigningKeys(State):
    """The API's copy of the keys that sign readers' tokens. It is lost on a restart."""

    where = InMemory(ViewerApi)
    copy_of = ReadSigningKeys
    starts = "old or never fetched"

    class Value(StrEnum):
        FETCHED_NOW = "fetched under ten seconds ago"
        FRESH = "fresh"
        OLD = "old or never fetched"
