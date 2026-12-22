from ostler.servicebook import Answer, Endpoint


class Healthy(Answer, code=200, shape={"status": "ok"}):
    pass


class ReadHealth(Endpoint):
    """Tells the platform that the API is up. It asks nothing of the table."""

    route = "GET /healthz"
    source = "viewer/server.go::Routes"

    def result(self) -> Healthy:
        return Healthy()
