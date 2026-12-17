from ostler.book import Answer, Endpoint, From
from ....shared.actors import reader
from ....shared.vendors import programs_report
from ...business.check_sign_in import CheckSignIn
from ...business.list_events import ListEvents

class ReadEvents(Endpoint):
    """Lists the 20 newest events to a signed-in reader."""
    route = "GET /api/events"
    by = reader
    headers = {"Authorization": CheckSignIn.token}
    read = From(ListEvents)
    calls = programs_report
    source = "viewer/server.go::Routes"

    def result(read):
        if read == "sign-in unreachable":
            return Answer(503, "sign-in unavailable")
        if read == "not signed in":
            return Answer(401, "unauthorized")
        if read == "store unreachable":
            return Answer(502, "store unavailable")
        return Answer(200, events=read.events, detail=read.detail,
                      detailUnavailable=read.detail_unavailable)
