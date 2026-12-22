from ostler.servicebook import fixture
from services.event_viewer.shared.actors import operator
from services.event_viewer.viewer.model.stored_events import Event
from services.event_viewer.evctl.evctl_send import EvctlSend

@fixture(Event)
def placed_order(order="o-1"):
    """An order event an operator sends to the bus with evctl. The list may not show it yet."""
    return (yield EvctlSend.by(operator, order=order))
