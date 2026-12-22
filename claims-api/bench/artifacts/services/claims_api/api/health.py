from __future__ import annotations

from ostler.servicebook import Answer, Endpoint


class Healthy(Answer, code=200, shape={"status": "ok"}):
    pass


class GetHealth(Endpoint):
    """Tells anybody that the desk is up, with no token asked."""

    route = "GET /healthz"
    source = "app/api/service.go::GetHealth"

    def result(self) -> Healthy:
        return Healthy()
