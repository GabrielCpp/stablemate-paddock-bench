from ostler.book import Resource

class ViewerApi(Resource):
    """Answers readers, with viewer serve. It is closed to the internet."""
    kind = "program"
    runs = "services.event-viewer.viewer"
    source = "infra/deploy.tf::aws_ecs_service.deployed[viewer-serve]"

class ViewerHandler(Resource):
    """Stores events, with viewer handle. Nothing can call it."""
    kind = "program"
    runs = "services.event-viewer.viewer"
    source = "infra/deploy.tf::aws_ecs_service.deployed[viewer-handle]"

class WebServer(Resource):
    """Serves the page. It is the only program the internet reaches."""
    kind = "program"
    runs = "services.event-viewer.web"
    source = "infra/deploy.tf::aws_ecs_service.deployed[web]"
