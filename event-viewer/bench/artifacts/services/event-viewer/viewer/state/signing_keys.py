from ostler.book import InMemory, State
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys
from ...infra.programs.resource import ViewerApi

class SigningKeys(State):
    """The API's copy of the keys that sign readers' tokens. It is lost on a restart."""
    where = InMemory(ViewerApi)
    copy_of = ReadSigningKeys
    permitted = ("fetched under ten seconds ago", "fresh", "old or never fetched")
    starts = "old or never fetched"
