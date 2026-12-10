"""The calls about notification preferences: read them, and change them."""

from ostler.book import STATUS, Answer, Bearer, Code, Rpc

from ..model import actions
from .shapes import GET_PREFERENCES, NOT_SIGNED_IN, PREFERENCES, SET_PREFERENCES
from .wiring import SERVER, WIRING


class GetPreferences(Rpc):
    rpc = "user.v1.UserService/GetPreferences"
    host = "user"
    auth = (Bearer(),)
    body = GET_PREFERENCES
    answers = (
        Answer(Code.OK, PREFERENCES, "every kind with its push, text and inbox switches, the language and the time zone"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "a service named nobody"),
        Answer(Code.PERMISSION_DENIED, STATUS, "a person asked for someone else's"),
        Answer(Code.NOT_FOUND, STATUS, "a service named a sub nobody has"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.GetPreferences", *actions.ReadPreferences.source, *WIRING)
    does = ("Reads a person's notification preferences: the defaults of their role, with each kind they chose in its place. "
            "A person reads their own; a service of the desk reads anyone's, by sub.")
    carries = actions.ReadPreferences


class SetPreferences(Rpc):
    rpc = "user.v1.UserService/SetPreferences"
    host = "user"
    auth = (Bearer(),)
    body = SET_PREFERENCES
    answers = (
        Answer(Code.OK, PREFERENCES, "the caller's preferences after the change"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "a kind is one the desk never sends, or the caller is a service"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.SetPreferences", *actions.SetPreferences.source, *WIRING)
    does = ("Changes the caller's choice for each kind sent, and their language and time zone when sent. "
            "The inbox switch is always on, whatever is sent.")
    carries = actions.SetPreferences


ALL = (GetPreferences, SetPreferences)
