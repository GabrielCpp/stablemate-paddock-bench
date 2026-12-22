from typing import Literal

from ostler.servicebook import Answer, Command, OneOf, Setting
from services.event_viewer.viewer.read_events import ReadEvents
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys
from services.third_party.launchdarkly.flags.operation import ReadFlagsInBrowser


class BadEnvironment(
    Answer, code=1, shape="Invalid environment variables:\n\n<the first one left out or empty>\n  - is required",
):
    pass


class CannotListen(Answer, code=1, shape="<why it cannot listen there>"):
    pass


class Listening(Answer, code=0, shape="Listening on http://0.0.0.0:<port>", stays_open=True):
    pass


class NodeBuild(Command):
    """Starts the web server and runs until it is stopped. It refuses to start without its settings."""

    typed = "node build"
    viewer: Literal["given", "empty", "missing"] = Setting(
        "VIEWER_URL", of=ReadEvents, code="web/src/env.js::variables")
    domain: Literal["given", "empty", "missing"] = Setting(
        "AUTH0_DOMAIN", of=ReadSigningKeys, code="web/src/env.js::variables")
    client: Literal["given", "empty", "missing"] = Setting(
        "AUTH0_CLIENT_ID", of=ReadSigningKeys, code="web/src/env.js::variables")
    audience: Literal["given", "empty", "missing"] = Setting(
        "AUTH0_AUDIENCE", of=ReadSigningKeys, code="web/src/env.js::variables")
    flags: Literal["given", "empty", "missing"] = Setting(
        "LD_CLIENT_ID", of=ReadFlagsInBrowser, code="web/src/env.js::variables")
    port: Literal["free", "taken", "not a port", "empty"] = Setting(
        "PORT", OneOf("free", "taken", "not a port"), default="3000", code="web/vite.config.js")
    source = "web/src/env.js::required"

    def result(self) -> BadEnvironment | CannotListen | Listening:
        given = (self.viewer, self.domain, self.client, self.audience, self.flags)
        if any(each != "given" for each in given):
            return BadEnvironment()
        if self.port == "taken" or self.port == "not a port" or self.port == "empty":
            return CannotListen()
        return Listening()
