from ostler.book import Answer, Command, Field
from ....shared.actors import operator
from .action import NoQueue, NoSignInService, NoTable, StartApi, StartHandler

class Serve(Command):
    """Starts the events API and runs until it is stopped."""
    words = "serve"
    by = operator
    settings = {
        "EVENTS_TABLE": Field(str),
        "AUTH0_DOMAIN": Field(str),
        "PORT": Field(int, required=False),
        "JWKS_CACHE_TTL": Field(str, required=False),
        "LD_SDK_KEY": Field(str, required=False),
        "LD_BASE_URI": Field(str, required=False),
    }
    does = StartApi
    answers = (Answer(0, stays_open=True),
               Answer(1, refuses=NoTable),
               Answer(1, refuses=NoSignInService))
    source = "viewer/serve.go::serveCommand"

class Handle(Command):
    """Starts the queue handler and runs until it is stopped."""
    words = "handle"
    by = operator
    settings = {"EVENTS_TABLE": Field(str), "EVENTS_QUEUE_URL": Field(str)}
    does = StartHandler
    answers = (Answer(0, stays_open=True),
               Answer(1, refuses=NoTable),
               Answer(1, refuses=NoQueue))
    source = "viewer/handle.go::handleCommand"
