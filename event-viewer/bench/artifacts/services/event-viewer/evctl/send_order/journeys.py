from ostler.book import Journey, until
from ...shared.actors import operator, reader
from ..list_events.operation import ListFromATerminal
from .operation import SendOrder

class TryTheWholePath(Journey):
    """An operator sends an order and finds it in the list, to know that everything between works."""
    def steps(self):
        sent = yield SendOrder.by(operator, order="o-1")
        yield until(ListFromATerminal.by(reader, type="OrderPlaced"),
                    lambda printed: any(sent.id in line for line in printed), within="10 seconds")
