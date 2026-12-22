from ostler.servicebook import Resource
from services.event_viewer.viewer.service import api_entry, queue_entry
from services.event_viewer.web.service import ui_entry


class ViewerApi(Resource):
    """Answers readers, with viewer serve. It is closed to the internet."""

    kind = "program"
    runs = api_entry
    source = "infra/deploy.tf::aws_ecs_service.deployed[viewer-serve]"


class ViewerHandler(Resource):
    """Stores events, with viewer handle. Nothing can call it."""

    kind = "program"
    runs = queue_entry
    source = "infra/deploy.tf::aws_ecs_service.deployed[viewer-handle]"


class WebServer(Resource):
    """Serves the page. It is the only program the internet reaches."""

    kind = "program"
    runs = ui_entry
    source = "infra/deploy.tf::aws_ecs_service.deployed[web]"
