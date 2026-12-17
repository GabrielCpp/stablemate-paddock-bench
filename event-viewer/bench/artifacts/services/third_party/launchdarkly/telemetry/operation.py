from ostler.book import Answer, Endpoint
from ..flags.operation import program

class ReportUse(Endpoint):
    """Takes which flags a program read, and for whom."""
    route = "POST /bulk"
    by = program
    answers = (Answer(202),)
    source = "https://launchdarkly.com/docs/sdk/features/events"

class ReportHealth(Endpoint):
    """Takes how the vendor's library runs inside a program."""
    route = "POST /diagnostic"
    by = program
    answers = (Answer(202),)
    source = "https://launchdarkly.com/docs/sdk/features/events"

class ReportUseInBrowser(Endpoint):
    """Takes which flags a page read."""
    route = "POST /events/bulk/{client}"
    answers = (Answer(202),)
    source = "https://launchdarkly.com/docs/sdk/features/events"

class ReportHealthInBrowser(Endpoint):
    """Takes how the vendor's library runs inside a page."""
    route = "POST /events/diagnostic/{client}"
    answers = (Answer(202),)
    source = "https://launchdarkly.com/docs/sdk/features/events"

class ReadGoals(Endpoint):
    """Tells a page which clicks and visits an experiment counts."""
    route = "GET /sdk/goals/{client}"
    answers = (Answer(200),)
    source = "https://launchdarkly.com/docs/sdk/client-side/javascript"
