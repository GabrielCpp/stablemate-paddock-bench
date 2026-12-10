"""The attachment service's one state: the attachments it keeps. Every call carries a token the identity provider
signed, and a call with none is turned away before it reaches anything."""

from __future__ import annotations

from ostler.book import Actor, Code, Collection, Index, Rule, State, Unique

from .records import AttachmentRecord


def _no_credential(call: object, s: "Desk", by: Actor | None) -> bool:
    return by is None and bool(getattr(type(call), "auth", ()))


MISSING_CREDENTIALS = Rule[object, "Desk"]("missing credentials", _no_credential, Code.UNAUTHENTICATED,
                                           why="Every call says who makes it, because what a caller may see depends on it.")


class Desk(State):
    attachments = Collection(AttachmentRecord, Unique("id"), Index("owner_id"))
    rules = (MISSING_CREDENTIALS,)

    def rows(self) -> tuple[AttachmentRecord, ...]:
        return tuple(self.attachments)
