from ostler.book import Action, Rule

class NotSignedIn(Rule):
    """The caller sent no token, or one the sign-in service did not give."""
    message = "unauthorized"
    source = "viewer/server.go::unauthorized"
    def broken(self, records, asked) -> bool:
        return asked.actor is None

class ListEvents(Action):
    """Reads the newest events and changes nothing."""
    rules = (NotSignedIn,)
    source = "viewer/store.go::Latest"
    def change(self, records, asked):
        return records
