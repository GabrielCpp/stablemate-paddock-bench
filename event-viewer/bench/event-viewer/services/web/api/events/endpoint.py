from __future__ import annotations

from typing import Any

from ostler.book import Answer, Bearer, Bytes, Endpoint, Passes

from ....viewer.api.read_events.endpoint import ReadEvents
from ....viewer.api.read_events.shapes import EVENTS


def whole(body: Any) -> Any:
    """the viewer's answer, whole"""
    return body


class ForwardEvents(Endpoint):
    method = "GET"
    path = "/api/events"
    host = "web"
    auth = (Bearer(),)
    answers = (
        Answer(200, EVENTS, "the viewer's answer, whole"),
        Answer(401, Bytes(), "the viewer refused the token, or none was sent; the body is the viewer's"),
        Answer(502, Bytes(), "the viewer could not be reached, and the body is the plain text viewer unavailable; or the viewer answered 502, and the body is the viewer's"),
        Answer(503, Bytes(), "the viewer could not check the token; the body is the viewer's"),
    )
    source = ("web/src/routes/api/events/+server.js::GET", "web/src/lib/viewer.js::readEvents")
    does = "Hands the browser the viewer's list of events, with the reader's token passed on."
    carries = None
    passes = Passes(asks=lambda step: ReadEvents(by=step.by), derived=whole, refused={401: 401, 502: 502, 503: 503})
