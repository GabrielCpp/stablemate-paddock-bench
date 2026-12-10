"""The events API: one read."""

from ostler.book import Answer, Bearer, Bytes, Endpoint

from ..model import actions
from .shapes import EVENTS



class ReadEvents(Endpoint):
    method = "GET"
    path = "/api/events"
    host = "api"
    auth = (Bearer(),)
    answers = (
        Answer(200, EVENTS, "the 50 newest events, with each detail only when the flag is on for the reader"),
        Answer(401, Bytes(), "no bearer token, or one the sign-in service did not sign; the body is the plain word unauthorized"),
        Answer(503, Bytes(), "the sign-in service's keys could not be fetched; the body is the plain text sign-in unavailable"),
    )
    source = ("api/server.go::events",)
    does = "Lists the 50 newest events, newest first."
    carries = actions.ReadEvents
