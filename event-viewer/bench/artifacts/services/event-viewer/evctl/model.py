"""evctl keeps nothing: it prints what the viewer answers, and it puts orders on the company bus for the viewer to
store."""

from __future__ import annotations

from ostler.book import Foreign, State
from ostler.book.dependencies import EventStream

from ..viewer.model.dependencies import COMPANY_BUS as VIEWER_BUS
from ..viewer.model.records import EventRecord

COMPANY_BUS = EventStream(VIEWER_BUS.name, source=VIEWER_BUS.source, settings={"evctl": "AWS_ENDPOINT_URL"})
STORED = Foreign(EventRecord, owner="services.event-viewer.viewer", reads=("id", "type", "source"))


class Prompt(State):
    """What evctl remembers between two calls, which is nothing."""

    def rows(self) -> tuple[object, ...]:
        return ()
