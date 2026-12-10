"""Every refusal the service gives, with its words as the service sends them."""

from __future__ import annotations

from typing import Any

from ostler.book import Code, Rule

from .cast import STRANGER
from .paging import offset
from .state import Notifications


def _role(by: Any) -> str:
    return getattr(by, "role", "customer")


not_signed_in = Rule[Any, Notifications](
    "missing credentials", lambda a, s, by: by is None, Code.UNAUTHENTICATED,
    why="Every call but health and reflection needs a bearer token; the interceptor turns away a call that carries none.")

bad_credential = Rule[Any, Notifications](
    "invalid token", lambda a, s, by: by is not None and by.handle == STRANGER.handle, Code.UNAUTHENTICATED,
    why="A token the identity provider did not sign, or one past its life, is no credential.")

people_only = Rule[Any, Notifications](
    "this call is for signed-in users", lambda a, s, by: _role(by) == "system", Code.PERMISSION_DENIED,
    why="An inbox and a phone belong to a person. The service token names no person, so it has no inbox to read and no "
        "phone to register.")

services_only = Rule[Any, Notifications](
    "only services can send notifications", lambda a, s, by: _role(by) != "system", Code.PERMISSION_DENIED,
    why="People are notified by what happens to their tickets, assets and reports. A person cannot write into another "
        "person's inbox, so only another service, holding the service token, may ask for a notification.")

send_needs_what_and_whom = Rule[Any, Notifications](
    "recipients, kind and title are required",
    lambda a, s, by: not (a.recipient_ids or ()) or not a.kind or not a.title, Code.INVALID_ARGUMENT,
    why="A notification nobody receives, or one with no kind to pick the channels by and no title to show, is no "
        "notification.")

bad_page_token = Rule[Any, Notifications](
    "invalid page token", lambda a, s, by: offset(a.page_token) is None, Code.INVALID_ARGUMENT,
    why="A page token is the offset the service itself wrote; anything else names no page.")

unknown_platform = Rule[Any, Notifications](
    "platform must be android or ios", lambda a, s, by: a.platform not in ("android", "ios"), Code.INVALID_ARGUMENT,
    why="The push provider delivers to Android and iOS phones only.")

no_push_token = Rule[Any, Notifications](
    "push_token is required", lambda a, s, by: not a.push_token, Code.INVALID_ARGUMENT,
    why="The push token is how the push provider finds the phone; a phone without one cannot be reached.")

SIGNED_IN = (not_signed_in, bad_credential)
A_PERSON = (*SIGNED_IN, people_only)
