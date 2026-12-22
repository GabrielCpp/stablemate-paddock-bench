from ostler.servicebook import Answer, Endpoint
from services.claims_api.shared.actors import visitor


class HealthOk(Answer, code=200):
    status: str = "ok"


class GetHealth(Endpoint):
    """Says the service is up, to anyone who asks."""

    route = "GET /healthz"
    by = visitor
    source = "app/api/service.go::Server.GetHealth"

    def result(self) -> HealthOk:
        return HealthOk(status="ok")
