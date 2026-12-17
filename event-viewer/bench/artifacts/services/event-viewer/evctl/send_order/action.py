from ostler.book import Action, Field, Rule

class NoOrder(Rule):
    """No order was given."""
    message = "usage: evctl send --order ID"
    source = "evctl/main.go::send"
    def broken(self, records, asked) -> bool:
        return asked.order is None

class PlaceOrder(Action):
    """Tells the bus that an order was placed."""
    takes = {"order": Field(str)}
    rules = (NoOrder,)
    source = "evctl/main.go::send"
    def change(self, records, asked):
        return records
