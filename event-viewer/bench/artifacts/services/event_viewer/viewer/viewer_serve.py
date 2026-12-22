from typing import Literal

from ostler.servicebook import Answer, Call, Command, Field, OneOf, Setting
from services.event_viewer.infra.storage.resource import EventsTable
from services.event_viewer.viewer.viewer import UnknownFlag
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys
from services.third_party.launchdarkly.flags.operation import ReadFlags


class UnknownServeCommand(Answer, code=1, shape='Error: unknown command "<word>" for "viewer serve"'):
    pass


class ServeTableRequired(Answer, code=1, shape="Error: EVENTS_TABLE is required"):
    pass


class DomainRequired(Answer, code=1, shape="Error: AUTH0_DOMAIN is required"):
    pass


class BadDuration(Answer, code=1, shape='Error: JWKS_CACHE_TTL: time: invalid duration "<value>"'):
    pass


class CannotListen(Answer, code=1, shape="Error: listen tcp: <why>"):
    pass


class Listening(Answer, code=0, shape="listening on :<port>", stays_open=True):
    pass


class ViewerServe(Command):
    """Starts the events API and runs until it is stopped."""

    typed = "viewer serve"
    extra: Literal["nothing", "a word", "an unknown option"] = OneOf(
        "nothing", "a word", "an unknown option", alone="the person types it", code="viewer/serve.go::serveCommand")
    table: Literal["given", "empty", "missing"] = Setting("EVENTS_TABLE", of=EventsTable, code="viewer/serve.go::serve")
    domain: Literal["given", "empty", "missing"] = Setting(
        "AUTH0_DOMAIN", of=ReadSigningKeys, code="viewer/serve.go::serve")
    keys_kept: Literal["a duration", "not a duration", "empty"] = Setting(
        "JWKS_CACHE_TTL", OneOf("a duration", "not a duration"), default="10m", code="viewer/serve.go::serve")
    port: Literal["free", "taken", "not a port", "empty"] = Setting(
        "PORT", OneOf("free", "taken", "not a port"), default="8080", code="viewer/serve.go::serve")
    settings = {"LD_SDK_KEY": Field(str, required=False), "LD_BASE_URI": Field(str, required=False)}
    calls = (Call(ReadFlags),)
    source = "viewer/serve.go::serve"

    def result(self) -> (
        UnknownServeCommand | UnknownFlag | ServeTableRequired | DomainRequired | BadDuration | CannotListen | Listening
    ):
        if self.extra == "a word":
            return UnknownServeCommand()
        if self.extra == "an unknown option":
            return UnknownFlag()
        if self.table != "given":
            return ServeTableRequired()
        if self.domain != "given":
            return DomainRequired()
        if self.keys_kept == "not a duration":
            return BadDuration()
        if self.port == "taken" or self.port == "not a port":
            return CannotListen()
        return Listening()
