from ostler.book import fixture
from ...shared.actors import operator
from ..model.dependencies import viewer
from .operation import SendOrder

@fixture(viewer.Event)
def placed_order(order="o-1"):
    """An order event an operator sends to the bus with evctl. The list may not show it yet."""
    return (yield SendOrder.by(operator, order=order))
