from ostler.servicebook import Answer, Endpoint, Nothing
from services.third_party.launchdarkly.flags.operation import program


class UseTaken(Answer, code=202):
    pass


class HealthTaken(Answer, code=202):
    pass


class GoalsSent(Answer, code=200):
    pass


class ReportUse(Endpoint):
    """Takes which flags a program read, and for whom."""

    route = "POST /bulk"
    by = program
    source = "https://launchdarkly.com/docs/sdk/features/events"

    def result(self) -> tuple[UseTaken, Nothing]:
        return UseTaken(), Nothing("it changes nothing the book keeps")


class ReportHealth(Endpoint):
    """Takes how the vendor's library runs inside a program."""

    route = "POST /diagnostic"
    by = program
    source = "https://launchdarkly.com/docs/sdk/features/events"

    def result(self) -> tuple[HealthTaken, Nothing]:
        return HealthTaken(), Nothing("it changes nothing the book keeps")


class ReportUseInBrowser(Endpoint):
    """Takes which flags a page read."""

    route = "POST /events/bulk/{client}"
    source = "https://launchdarkly.com/docs/sdk/features/events"

    def result(self) -> tuple[UseTaken, Nothing]:
        return UseTaken(), Nothing("it changes nothing the book keeps")


class ReportHealthInBrowser(Endpoint):
    """Takes how the vendor's library runs inside a page."""

    route = "POST /events/diagnostic/{client}"
    source = "https://launchdarkly.com/docs/sdk/features/events"

    def result(self) -> tuple[HealthTaken, Nothing]:
        return HealthTaken(), Nothing("it changes nothing the book keeps")


class ReadGoals(Endpoint):
    """Tells a page which clicks and visits an experiment counts."""

    route = "GET /sdk/goals/{client}"
    source = "https://launchdarkly.com/docs/sdk/client-side/javascript"

    def result(self) -> GoalsSent:
        return GoalsSent()
