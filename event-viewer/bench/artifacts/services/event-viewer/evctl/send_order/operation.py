from ostler.book import Answer, Call, Command, Field, Unseen
from ...shared.actors import operator
from ..model.dependencies import viewer
from .action import NoOrder, PlaceOrder

bus_down = Answer(1, "the bus refused the event")

class SendOrder(Command):
    """Puts an OrderPlaced event on the company bus, as the orders service does."""
    words = "send --order {order}"
    by = operator
    settings = {"EVCTL_BUS": Field(str, required=False)}
    does = PlaceOrder
    answers = (Answer(0, "sent OrderPlaced on company-bus: {id}"), Answer(2, refuses=NoOrder), bus_down)
    calls = (Call(viewer, "EventArrived", sends={
        "type": "OrderPlaced", "source": "com.example.orders",
        "detail": lambda asked: {"orderId": asked.order}}),)
    source = "evctl/main.go::send"

Unseen(bus_down, "The stand-in of the platform accepts every event.")
