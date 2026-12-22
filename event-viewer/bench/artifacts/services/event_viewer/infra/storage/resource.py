from ostler.servicebook import Grant, Resource
from services.event_viewer.infra.programs.resource import ViewerApi, ViewerHandler


class EventsTable(Resource):
    """Keeps the events. The API can only read it, and the handler can only write it."""

    kind = "table"
    allows = (Grant(ViewerApi, "query"), Grant(ViewerHandler, "put"))
    source = "infra/store.tf::aws_dynamodb_table.events"
