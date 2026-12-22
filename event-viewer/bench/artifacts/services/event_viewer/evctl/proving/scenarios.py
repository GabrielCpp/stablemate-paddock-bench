"""The use cases of the evctl manual, played."""

from ostler.servicebook import Journey, signed_in_again, step, typed, unique, until
from services.event_viewer.evctl.evctl_list import EventLines, EvctlList
from services.event_viewer.evctl.evctl_new_key import EvctlNewKey, NewKeyMade
from services.event_viewer.evctl.evctl_send import EvctlSend
from services.event_viewer.evctl.proving.fixtures import placed_order
from services.event_viewer.shared.actors import colleague, operator, reader
from services.event_viewer.viewer.proving.fixtures import new_event


class EvctlU1(Journey):
    """Check the whole path"""

    manual = "systems/event-viewer/manuals/evctl.md#U1"

    def steps(self):
        yield step("Type `evctl send --order 1001`. It prints `sent OrderPlaced` and the id of the event.")
        sent = yield EvctlSend.by(operator, order="1001")
        assert "sent OrderPlaced" in sent.text
        yield step(
            "Type `evctl list`. Within 15 seconds a line shows the same id, with `OrderPlaced` and "
            "`com.example.orders`."
        )
        listed = yield until(EvctlList.by(reader), lambda answer: sent.id in answer.text, within="15 seconds")
        line = next(line for line in listed.text.splitlines() if sent.id in line)
        assert "OrderPlaced" in line
        assert "com.example.orders" in line
        yield step("Result: the line of your order is the first of the list, so the path works.")
        assert listed.text.splitlines()[0] == line


class EvctlU2(Journey):
    """List one type of event"""

    manual = "systems/event-viewer/manuals/evctl.md#U2"

    def steps(self):
        other = yield new_event(type="OrderPlacedTwice", source=unique("com.example.other-{}"))
        order = yield placed_order()
        yield until(EvctlList.by(reader), lambda answer: other.id in answer.text and order.id in answer.text,
                    within="15 seconds")
        yield step("Type `evctl list --type OrderPlaced`. The order is printed.")
        listed = yield EvctlList.by(reader, type="OrderPlaced", expect=EventLines)
        assert order.id in listed.text
        yield step("Result: every line printed is an `OrderPlaced`, and the other event is not there.")
        assert all("OrderPlaced" in line.split() for line in listed.text.splitlines())
        assert other.id not in listed.text


class EvctlU3(Journey):
    """Replace the key that signs readers in"""

    manual = "systems/event-viewer/manuals/evctl.md#U3"

    def steps(self):
        order = yield placed_order()
        yield until(EvctlList.by(colleague), lambda answer: order.id in answer.text, within="15 seconds")
        yield step("Type `evctl new-key`. It prints the name of the new key.")
        made = yield EvctlNewKey.by(operator, expect=NewKeyMade)
        assert made.text.strip().removeprefix("new tokens are signed by ")
        yield step(
            "Ask the sign-in service for a new proof, put it in `EVCTL_TOKEN` and type `evctl list`. "
            "Within 15 seconds it prints the events."
        )
        yield signed_in_again(reader)
        yield until(EvctlList.by(reader), lambda answer: order.id in answer.text, within="15 seconds")
        yield step("Type `evctl list` with the old proof. It prints the events too.")
        kept = yield EvctlList.by(colleague, expect=EventLines)
        assert order.id in kept.text
        yield step("Result: new proofs carry the new key, and nobody who was signed in is sent away.")
        assert "unauthorized" not in kept.text


class EvctlU4(Journey):
    """Correct a command typed wrong"""

    manual = "systems/event-viewer/manuals/evctl.md#U4"

    def steps(self):
        order = yield placed_order()
        before = yield until(EvctlList.by(reader), lambda answer: order.id in answer.text, within="15 seconds")
        yield step("Type `evctl send`. It prints `usage: evctl send --order ID` and fails.")
        answer = yield typed("evctl send", operator)
        assert "usage: evctl send --order ID" in answer.text
        assert answer.code != 0
        yield step(
            "Type `evctl sned --order 1001`. It names `sned` as unknown and lists the commands it "
            "knows."
        )
        answer = yield typed("evctl sned --order 1001", operator)
        assert "unknown command sned" in answer.text
        assert all(word in answer.text for word in ("list", "send", "new-key"))
        yield step("Result: no order was sent.")
        marker = yield new_event(type="UserRegistered", source=unique("com.example.marker-{}"))
        after = yield until(EvctlList.by(reader), lambda answer: marker.id in answer.text, within="15 seconds")
        assert after.text.splitlines()[1:2] == before.text.splitlines()[:1]
