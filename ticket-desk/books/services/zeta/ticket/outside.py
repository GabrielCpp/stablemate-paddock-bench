"""What happens to a ticket without a call: the clock. The autoclose worker, `zeta-ticket handle autoclose`, runs a
pass every minute and closes each ticket resolved longer ago than the autoclose window, seventy-two hours in the
stack. No call of the service puts a ticket's resolution three days back, so no journey reaches the moment yet."""

from ostler.book import Arrange

from .fixtures import Target
from .model import actions


class ThreeDaysPassAfterResolution(Arrange[Target]):
    does = ("Three days pass since the desk resolved a ticket and the customer did not reopen it. The autoclose worker "
            "closes it in the name of svc:autoclose, and the history says so.")
    carries = actions.AutoClose
    source = ("repo://zeta/ticket/handlers/autoclose.go::AutoClose.Run", "repo://zeta/ticket/handlers/autoclose.go::NewAutoClose",
              "repo://zeta/ticket/app/container.go::Container.AutoClose", "repo://zeta/ticket/app/commands.go::NewRootCmd")
