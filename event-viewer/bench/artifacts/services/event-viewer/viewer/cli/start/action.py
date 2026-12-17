from ostler.book import Action, Rule

class NoTable(Rule):
    """The setting that names the table is missing."""
    message = "Error: EVENTS_TABLE is required"
    source = "viewer/main.go::requireEnv"
    def broken(self, records, asked) -> bool:
        return not asked.EVENTS_TABLE

class NoSignInService(Rule):
    """The setting that gives the sign-in service's address is missing."""
    message = "Error: AUTH0_DOMAIN is required"
    source = "viewer/main.go::requireEnv"
    def broken(self, records, asked) -> bool:
        return not asked.AUTH0_DOMAIN

class NoQueue(Rule):
    """The setting that gives the queue's address is missing."""
    message = "Error: EVENTS_QUEUE_URL is required"
    source = "viewer/main.go::requireEnv"
    def broken(self, records, asked) -> bool:
        return not asked.EVENTS_QUEUE_URL

class StartApi(Action):
    """Starts answering readers. It changes no event."""
    rules = (NoTable, NoSignInService)
    source = "viewer/serve.go::serve"
    def change(self, records, asked):
        return records

class StartHandler(Action):
    """Starts taking events off the queue. It changes no event by itself."""
    rules = (NoTable, NoQueue)
    source = "viewer/handle.go::handle"
    def change(self, records, asked):
        return records
