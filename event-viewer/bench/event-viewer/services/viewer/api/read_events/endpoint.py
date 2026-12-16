from __future__ import annotations

from ostler.book import Answer, Bearer, Bytes, Endpoint

from .action import ListNewestEvents
from .shapes import EVENTS


class ReadEvents(Endpoint):
    method = "GET"
    path = "/api/events"
    host = "viewer"
    auth = (Bearer(),)
    answers = (
        Answer(200, EVENTS, "the 20 newest events, with each detail only when the flag is on for the reader"),
        Answer(401, Bytes(), "no bearer token, or one the sign-in service did not sign; the body is the plain word unauthorized"),
        Answer(502, Bytes(), "the store could not be read; the body is the plain text store unavailable"),
        Answer(503, Bytes(), "the sign-in service's keys could not be fetched; the body is the plain text sign-in unavailable"),
    )
    source = ("viewer/server.go::events", "viewer/auth.go::Verify", "viewer/flags.go::ShowDetail")
    does = "Lists the 20 newest events, newest first."
    carries = ListNewestEvents
