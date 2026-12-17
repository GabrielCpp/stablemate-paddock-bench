from ostler.book import Answer, Call, Endpoint, Listed, Unreachable, Unseen
from ....shared.actors import reader
from ....shared.vendors import auth0, launchdarkly, programs_report, show_detail
from ...model.records import Event
from .action import ListEvents, NotSignedIn

newest = Listed(Event, order="storedAt", newest_first=True, most=20)
store_down = Answer(502, "store unavailable")

class ReadEvents(Endpoint):
    """Lists the 20 newest events, with the detail of each for a reader whose flag is on."""
    route = "GET /api/events"
    by = reader
    does = ListEvents
    answers = (Answer(200, {"events": newest}, when={"events.detail": show_detail}),
               Answer(401, refuses=NotSignedIn),
               store_down)
    calls = (Call(auth0, "ReadSigningKeys",
                  refused={Unreachable: Answer(503, "sign-in unavailable")}),
             Call(launchdarkly, "ReadFlags",
                  refused={Unreachable: Answer(200, {"events": newest, "detailUnavailable": True},
                                               when={"events.detail": show_detail})}),
             *programs_report)
    source = "viewer/server.go::events"

Unseen(store_down, "The local stack has no way to lose the table alone.",
       proven_in="viewer/server_test.go::TestStoreFailure")
