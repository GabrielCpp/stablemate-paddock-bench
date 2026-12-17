from ostler.book import Answer, Command, OneOf, Setting
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys
from services.third_party.launchdarkly.flags.operation import ReadFlagsInBrowser
from ....viewer.api.read_events.endpoint import ReadEvents

class NodeBuild(Command):
    """Starts the web server and runs until it is stopped. It refuses to start without its settings."""
    typed = "node build"
    viewer = Setting("VIEWER_URL", of=ReadEvents, code="web/src/env.js::variables")
    domain = Setting("AUTH0_DOMAIN", of=ReadSigningKeys, code="web/src/env.js::variables")
    client = Setting("AUTH0_CLIENT_ID", of=ReadSigningKeys, code="web/src/env.js::variables")
    audience = Setting("AUTH0_AUDIENCE", of=ReadSigningKeys, code="web/src/env.js::variables")
    flags = Setting("LD_CLIENT_ID", of=ReadFlagsInBrowser, code="web/src/env.js::variables")
    port = Setting("PORT", OneOf("free", "taken", "not a port"), default="3000",
                   code="web/vite.config.js")
    source = "web/src/env.js::required"

    def result(viewer, domain, client, audience, flags, port):
        if any(each != "given" for each in (viewer, domain, client, audience, flags)):
            return Answer(1, "Invalid environment variables: <each one left out or empty> - is required")
        if port == "taken" or port == "not a port" or port == "empty":
            return Answer(1, "<why it cannot listen there>")
        return Answer(0, "Listening on http://0.0.0.0:<port>", stays_open=True)
