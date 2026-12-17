from ostler.book import Action, Rule

class NoAddress(Rule):
    """The setting that gives the viewer's address is missing."""
    message = "EVCTL_API_URL is not set: give it the events API address"
    source = "evctl/main.go::list"
    def broken(self, records, asked) -> bool:
        return not asked.EVCTL_API_URL

class AskTheViewer(Action):
    """Reads the events the viewer lists and keeps nothing."""
    rules = (NoAddress,)
    source = "evctl/main.go::list"
    def change(self, records, asked):
        return records
