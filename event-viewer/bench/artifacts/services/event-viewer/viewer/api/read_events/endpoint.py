from ostler.book import Endpoint
from ....shared.actors import reader
from ....shared.vendors import programs_report
from .action import ListEvents

class ReadEvents(Endpoint):
    """Lists the 20 newest events to a signed-in reader."""
    route = "GET /api/events"
    by = reader
    does = ListEvents
    calls = programs_report
    source = "viewer/server.go::Routes"
