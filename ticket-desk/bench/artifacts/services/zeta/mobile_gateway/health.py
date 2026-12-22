from ostler.servicebook import Answer, Endpoint


class Serving(Answer, code=200, shape={"service": "mobile-gateway", "status": "SERVING"}):
    pass


class GetHealth(Endpoint):
    """Says that the gateway takes calls."""

    route = "GET /healthz"
    source = "mobile-gateway/rest/rest.go::NewHandler"

    def result(self) -> Serving:
        return Serving()
