from ostler.book import Journey, until
from ...shared.actors import operator, reader
from ..surface.cli.evctl_list import EvctlList
from ..surface.cli.evctl_send import EvctlSend

class TryTheWholePath(Journey):
    """An operator sends an order and finds it in the list, to know that everything between works."""
    def steps(self):
        sent = yield EvctlSend.by(operator, order="o-1")
        yield until(EvctlList.by(reader, type="OrderPlaced"),
                    lambda printed: any(sent.id in line for line in printed), within="10 seconds")
