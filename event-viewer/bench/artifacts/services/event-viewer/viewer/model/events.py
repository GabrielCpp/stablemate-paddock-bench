"""The events the viewer hears on the bus."""

from ostler.book import Event, Field, Id, Object, Str

from .dependencies import COMPANY_BUS
from .records import Order


class OrderPlacedEvent(Event):
    """A customer placed an order."""

    name = "OrderPlaced"
    source = COMPANY_BUS.source
    owner = "the orders service, which has no book under this root, or a person with evctl, whose book is services.event-viewer.evctl"
    detail = Object("OrderPlacedDetail", orderId=Field(Id(Order, of=Str(), strangers="the orders service chooses it"), does="the order's id"))
