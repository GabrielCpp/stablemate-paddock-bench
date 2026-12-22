"""The use cases of the events page's manual, played."""

from ostler.servicebook import Journey, clear, fixture, start, step, stop, turned, unique, until
from services.event_viewer.shared.actors import bus, reader
from services.event_viewer.shared.flags import show_detail
from services.event_viewer.viewer.event_arrived import EventArrived
from services.event_viewer.viewer.model.stored_events import Event
from services.event_viewer.viewer.proving.fixtures import new_event
from services.event_viewer.viewer.read_events import ReadEvents
from services.event_viewer.web.event_list import EventList

SERVER_DOWN = "Can't reach the server. Retrying every 5 seconds."


@fixture(Event)
def stored(source, detail=None):
    """An order from this source, which the list of events already holds."""
    event = yield new_event(source=source, detail=detail or {"orderId": "o-1"})
    yield until(ReadEvents.by(reader), lambda answer: event in answer.events, within="10 seconds")
    return event


def sources_of(page):
    return [row["Source"] for row in page.seen.rows]


class EventsPageU1(Journey):
    """See what happened last"""

    manual = "systems/event-viewer/manuals/events-page.md#U1"

    def steps(self):
        first, second = unique("com.example.first-{}"), unique("com.example.second-{}")
        yield stored(source=first)
        yield stored(source=second)
        yield step("Open the page. A table named Events shows both orders, each with its type and its source.")
        page = yield EventList.by(reader)
        assert page.seen.has("table", "Events")
        types = {row["Source"]: row["Type"] for row in page.seen.rows}
        assert types.get(first) == "OrderPlaced"
        assert types.get(second) == "OrderPlaced"
        yield step("Read the table from the top. The later order is above the earlier one.")
        sources = [row["Source"] for row in page.seen.rows]
        assert sources.index(second) < sources.index(first)
        yield step("Result: the first row is the last thing that happened.")
        assert sources[0] == second


class EventsPageU2(Journey):
    """Watch an order arrive"""

    manual = "systems/event-viewer/manuals/events-page.md#U2"

    def steps(self):
        before, arriving = unique("com.example.before-{}"), unique("com.example.arriving-{}")
        yield stored(source=before)
        yield EventList.by(reader)
        yield step(
            "Leave the page open while the customer places the order. The order shows within 15 "
            "seconds, and you did not reload."
        )
        yield new_event(source=arriving)
        page = yield until(EventList.by(reader), lambda answer: arriving in sources_of(answer), within="15 seconds")
        yield step("Result: the new order is above the rows that were there before.")
        sources = sources_of(page)
        assert sources.index(arriving) < sources.index(before)


class EventsPageU3(Journey):
    """Read what an event says"""

    manual = "systems/event-viewer/manuals/events-page.md#U3"

    def steps(self):
        yield turned(show_detail, reader)
        source, order = unique("com.example.detail-{}"), unique("order-{}")
        yield stored(source=source, detail={"orderId": order})
        yield step("Open the page. The table has a column named Detail.")
        page = yield EventList.by(reader)
        assert page.seen.has("columnheader", "Detail")
        yield step("Read the row of the order. Its detail names the number of the order.")
        assert order in next(row["Detail"] for row in page.seen.rows if row["Source"] == source)
        yield step(
            "Have details turned off for you, and leave the page open. The column Detail leaves within "
            "15 seconds."
        )
        yield turned(show_detail, reader, on=False)
        page = yield until(EventList.by(reader), lambda answer: not answer.seen.has("columnheader", "Detail"),
                           within="15 seconds")
        yield step("Result: the order is still in the table, and nothing on the page names its number.")
        assert source in sources_of(page)
        assert order not in page.seen.text


class EventsPageU4(Journey):
    """Come in for the first time"""

    manual = "systems/event-viewer/manuals/events-page.md#U4"

    def steps(self):
        source = unique("com.example.signed-in-{}")
        yield stored(source=source)
        yield clear("ui")
        yield step("Open the page. You are sent to the company's sign-in page, and you see no event.")
        page = yield EventList.by(None)
        assert page.seen.has("textbox", "Email or username")
        assert source not in page.seen.text
        yield step("Type your email and your password. You come back to the page, and it shows the events.")
        page = yield EventList.by(reader)
        assert page.passed
        assert source in sources_of(page)
        yield step("Reload the page. It shows the events and does not ask you to sign in again.")
        page = yield EventList.by(reader)
        assert source in sources_of(page)
        yield step("Result: you read the events with one sign-in.")
        assert not page.passed


class EventsPageU5(Journey):
    """Open the page before anything happened"""

    manual = "systems/event-viewer/manuals/events-page.md#U5"
    starts_empty = True

    def steps(self):
        yield step("Open the page. It reads \"No events yet.\" and shows no table.")
        page = yield EventList.by(reader)
        assert page.seen.has("paragraph", "No events yet.")
        assert not page.seen.has("table")
        yield step("Result: you know that the page works and that nothing happened.")
        assert not page.seen.has("alert")


class EventsPageU6(Journey):
    """Count an event that was sent twice"""

    manual = "systems/event-viewer/manuals/events-page.md#U6"

    def steps(self):
        source, marker = unique("com.example.twice-{}"), unique("com.example.marker-{}")
        event = yield stored(source=source)
        yield EventArrived.by(bus, id=event.id, type=event.type, source=source, detail=event.detail)
        yield stored(source=marker)
        yield step("Open the page. The order has one row.")
        page = yield EventList.by(reader)
        assert sources_of(page).count(source) == 1
        yield step("Result: you count one order, as the customer placed one.")
        sources = sources_of(page)
        assert sources.index(marker) + 1 == sources.index(source)


class EventsPageU7(Journey):
    """Look after a busy hour"""

    manual = "systems/event-viewer/manuals/events-page.md#U7"

    def steps(self):
        orders = [unique(f"com.example.busy-{number}-{{}}") for number in range(21)]
        for order in orders:
            yield stored(source=order)
        yield step("Open the page. The table has 20 rows.")
        page = yield EventList.by(reader)
        assert len(page.seen.rows) == 20
        yield step(
            "Look for the first of the 21 orders. It is not in the table, and the last one is on the "
            "first row."
        )
        sources = sources_of(page)
        assert orders[0] not in sources
        assert sources[0] == orders[-1]
        yield step("Result: you see the 20 newest events.")
        assert sources == orders[:0:-1]


class EventsPageU8(Journey):
    """Keep reading while the server is down"""

    manual = "systems/event-viewer/manuals/events-page.md#U8"

    def steps(self):
        source = unique("com.example.kept-{}")
        yield stored(source=source)
        yield EventList.by(reader)
        yield stop("ui")
        yield step(
            "Wait 15 seconds. The page warns \"Can't reach the server. Retrying every 5 seconds.\" and "
            "the order is still in the table."
        )
        page = yield until(EventList.by(reader), lambda answer: answer.seen.has("alert", SERVER_DOWN), within="15 seconds")
        assert source in sources_of(page)
        yield step("Wait until the server answers again. The warning leaves within 15 seconds.")
        yield start("ui")
        page = yield until(EventList.by(reader), lambda answer: not answer.seen.has("alert"), within="15 seconds")
        yield step("Result: you never lost the rows you were reading.")
        assert source in sources_of(page)
