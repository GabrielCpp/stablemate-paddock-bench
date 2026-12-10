from ostler.book import Event, Field, Object, Str

from .dependencies import COMPANY_BUS


class OrderSent(Event):
    """An order evctl put on the company bus by hand."""

    name = "OrderPlaced"
    source = COMPANY_BUS.source
    owner = "evctl, which puts it on the bus the orders service uses"
    detail = Object("OrderSentDetail", orderId=Field(Str(), does="the order id given to evctl send"))
