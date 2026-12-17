from ostler.book import Answer, Command, Grant, OneOf, Option, Sends, Setting
from ...infra.delivery.resource import CompanyBus
from ...viewer.queue.store_event.message import EventArrived

class EvctlSend(Command):
    """Puts an OrderPlaced event on the company bus, as the orders service does."""
    typed = "evctl send"
    options = OneOf("understood", "not understood", alone="the person types them",
                    code="evctl/main.go::send")
    order = Option("--order", code="evctl/main.go::send")
    bus_name = Setting("EVCTL_BUS", default="company-bus",
                       code=("evctl/main.go::send", "evctl/main.go::defaultBus"))
    bus = OneOf("takes the event", "refuses the event", of=CompanyBus, code="evctl/main.go::send")
    needs = (Grant(CompanyBus, "put events"),)
    source = "evctl/main.go::send"

    def result(options, order, bus_name, bus):
        if options == "not understood" or order == "missing":
            return Answer(2, "usage: evctl send --order ID")
        if bus == "refuses the event":
            return Answer(1, "the bus refused the event: <why>")
        name = "<EVCTL_BUS>" if bus_name == "given" else "company-bus"
        return (Answer(0, f"sent OrderPlaced on {name}: <id>"),
                Sends(EventArrived, type="OrderPlaced", source="com.example.orders",
                      detail={"orderId": order}))
