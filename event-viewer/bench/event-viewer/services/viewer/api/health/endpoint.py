from __future__ import annotations

from ostler.book import Answer, Endpoint, Field, Object, Str

from .action import CheckHealth


class Health(Endpoint):
    method = "GET"
    path = "/healthz"
    host = "viewer"
    answers = (Answer(200, Object("Health", status=Field(Str(), does="always ok")), "the process answers"),)
    source = ("viewer/server.go::Routes",)
    does = "Says the API process is up. It asks neither the store nor the sign-in service."
    carries = CheckHealth
