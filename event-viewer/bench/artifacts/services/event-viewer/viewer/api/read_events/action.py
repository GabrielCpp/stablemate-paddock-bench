from ostler.book import Action, Answer, Newest, OneOf
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys
from ....infra.storage.resource import EventsTable
from ....shared.vendors import show_detail
from ...model.records import Event

class ListEvents(Action):
    """Reads the newest events, with the detail of each for a reader whose flag is on."""
    sign_in = OneOf("valid", "missing", "signed by another key", "for another audience", "expired",
                    "cannot be checked", of=ReadSigningKeys, code="viewer/auth.go::Verify")
    stored = Newest(Event, of=EventsTable, most=20,
                    code=("viewer/server.go::eventLimit", "viewer/store.go::Latest"))
    flag = OneOf("on", "off", "unknown", of=show_detail, code="viewer/flags.go::ShowDetail")
    source = "viewer/server.go::events"

    def result(sign_in, stored, flag):
        if sign_in == "cannot be checked":
            return Answer(503, "sign-in unavailable")
        if sign_in != "valid":
            return Answer(401, "unauthorized")
        if stored == "unreachable":
            return Answer(502, "store unavailable")
        return Answer(200, events=stored, detail=flag == "on" and stored != "none",
                      detailUnavailable=flag == "unknown")
