"""The ticket service as a surface. Every call goes out through grpcurl to the ticket API, carrying the token of the
account the step names. A cell opens its own tickets and reads only those, so putting the world back asks nothing of
the app: `restore` leaves every ticket as it found it, its own included.

The SLA service writes its clock onto a ticket a moment after every change, through SyncSla, and the ticket service
saves a ticket only over the version it read. A call whose save lands between the SLA service's read and write is
refused with "the record changed, retry" and writes nothing. The surface does what the message asks, as every client
of the service must: it sends the same call again, a few times at most. DISAGREEMENTS.md entry 1 says why the book
counts the refusal against the app."""

from __future__ import annotations

import json

from ostler.book import Code, GrpcClient
from ostler.book.status import Status

from ..shared.surface import ZetaSurface

RACED = "the record changed, retry"
ATTEMPTS = 5


def raced(status: Status, raw: bytes) -> bool:
    """Whether the save lost the race with another writer of the same ticket, and so wrote nothing."""
    if status != Code.FAILED_PRECONDITION:
        return False
    try:
        body = json.loads(raw or b"{}")
    except ValueError:
        return False
    return isinstance(body, dict) and body.get("message") == RACED


class Retrying(GrpcClient):
    """A client that sends a call again when the service asks it to retry, and only then. It retries at the wire, so a
    step, a cell, an input class and an arrangement are all sent the same way."""

    def transport(self, method: str, url: str, headers: dict[str, str], data: bytes | None) -> tuple[Status, bytes]:
        status, raw = super().transport(method, url, headers, data)
        for _ in range(ATTEMPTS - 1):
            if not raced(status, raw):
                break
            status, raw = super().transport(method, url, headers, data)
        return status, raw


class TicketSurface(ZetaSurface):
    host = "ticket"
    client_type = Retrying

    def restore(self) -> None:
        pass
