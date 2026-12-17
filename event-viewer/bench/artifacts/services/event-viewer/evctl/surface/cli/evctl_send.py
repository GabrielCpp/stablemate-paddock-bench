from ostler.book import Answer, Command, From, Grant, OneOf, Setting
from ....infra.delivery.resource import CompanyBus
from ...business.send_order import SendOrder

class EvctlSend(Command):
    """Sends one order event from a terminal."""
    typed = "evctl send"
    takes = {"--order": SendOrder.order}
    options = OneOf("understood", "not understood", "no --order", alone="the person types them",
                    code="evctl/main.go::send")
    bus_name = Setting("EVCTL_BUS", default="company-bus",
                       code=("evctl/main.go::send", "evctl/main.go::defaultBus"))
    sent = From(SendOrder)
    needs = (Grant(CompanyBus, "put events"),)
    source = "evctl/main.go::send"

    def result(options, bus_name, sent):
        if options != "understood":
            return Answer(2, "usage: evctl send --order ID")
        if sent == "refused":
            return Answer(1, "the bus refused the event: <why>")
        name = "<EVCTL_BUS>" if bus_name == "given" else "company-bus"
        return Answer(0, f"sent OrderPlaced on {name}: <id>", id=sent.id)
