from ostler.book import Answer, Command, Field, OneOf, Setting
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys
from ....infra.storage.resource import EventsTable
from ....shared.vendors import flags_followed

class ViewerServe(Command):
    """Starts the events API and runs until it is stopped."""
    typed = "viewer serve"
    extra = OneOf("nothing", "a word", "an unknown option", alone="the person types it",
                  code="viewer/serve.go::serveCommand")
    table = Setting("EVENTS_TABLE", of=EventsTable, code="viewer/serve.go::serve")
    domain = Setting("AUTH0_DOMAIN", of=ReadSigningKeys, code="viewer/serve.go::serve")
    keys_kept = Setting("JWKS_CACHE_TTL", OneOf("a duration", "not a duration"), default="10m",
                        code="viewer/serve.go::serve")
    port = Setting("PORT", OneOf("free", "taken", "not a port"), default="8080",
                   code="viewer/serve.go::serve")
    settings = {"LD_SDK_KEY": Field(str, required=False), "LD_BASE_URI": Field(str, required=False)}
    calls = flags_followed
    source = "viewer/serve.go::serve"

    def result(extra, table, domain, keys_kept, port):
        if extra == "a word":
            return Answer(1, 'Error: unknown command "<word>" for "viewer serve"')
        if extra == "an unknown option":
            return Answer(1, "Error: unknown flag: <option>")
        if table != "given":
            return Answer(1, "Error: EVENTS_TABLE is required")
        if domain != "given":
            return Answer(1, "Error: AUTH0_DOMAIN is required")
        if keys_kept == "not a duration":
            return Answer(1, 'Error: JWKS_CACHE_TTL: time: invalid duration "<value>"')
        if port == "taken" or port == "not a port":
            return Answer(1, "Error: listen tcp: <why>")
        return Answer(0, "listening on :<port>", stays_open=True)
