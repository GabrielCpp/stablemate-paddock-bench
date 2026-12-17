from ostler.book import fixture
from ...shared.actors import operator
from ...viewer.state.stored_events import Event
from ..surface.cli.evctl_send import EvctlSend

@fixture(Event)
def placed_order(order="o-1"):
    """An order event an operator sends to the bus with evctl. The list may not show it yet."""
    return (yield EvctlSend.by(operator, order=order))
