"""How a ticket event reaches the knowledge service in a play: straight onto the service's own queue, in the envelope
the bus would have wrapped it in. The bus would also hand a ticket event to the SLA, notification and audit services,
which would act on a ticket that does not exist, so the book skips the bus and feeds the one listener it describes."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from typing import Any, Callable

from ostler.book import CannotArrange, Delivery, Event

SIGNATURE = "AWS4-HMAC-SHA256 Credential=test/20260101/us-east-1/sqs/aws4_request, SignedHeaders=host, Signature=0"


class KnowledgeQueue(Delivery):
    """The event as the model writes it names articles by the model's ids. The surface lends the queue the ids the
    app issued, `real`, so the message names each article as the app knows it."""

    def __init__(self, queue_url: str):
        self.queue_url = queue_url
        self.real: Callable[[str], str | None] = lambda model_id: None

    def article(self, model_id: str) -> str:
        return self.real(model_id) or model_id

    def spoken(self, detail: dict[str, Any]) -> dict[str, Any]:
        snapshot = dict(detail.get("snapshot") or {})
        snapshot["article_ids"] = [self.article(i) for i in snapshot.get("article_ids") or []]
        changes = [{**c, "from": ",".join(sorted(self.article(i) for i in c["from"].split(",") if i)),
                    "to": ",".join(sorted(self.article(i) for i in c["to"].split(",") if i))}
                   if c.get("field") == "article_ids" else c for c in detail.get("changes") or []]
        return {**detail, "snapshot": snapshot, "changes": changes}

    def place(self, event: type[Event], detail: dict[str, Any]) -> None:
        detail = self.spoken(detail)
        envelope = {"id": f"book-{uuid.uuid4()}", "detail-type": event.name, "source": event.source,
                    "time": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "detail": detail}
        form = urllib.parse.urlencode({"Action": "SendMessage", "MessageBody": json.dumps(envelope)}).encode()
        request = urllib.request.Request(self.queue_url, data=form, method="POST", headers={
            "Content-Type": "application/x-www-form-urlencoded", "Authorization": SIGNATURE})
        try:
            with urllib.request.urlopen(request, timeout=10) as answer:
                answer.read()
        except OSError as failed:
            raise CannotArrange(f"the knowledge queue at {self.queue_url} took no message: {failed}") from failed

    def open_tap(self) -> None:
        raise NotImplementedError("the knowledge service emits no event, so the book taps nothing")

    def tapped(self) -> list[tuple[str, dict[str, Any]]]:
        raise NotImplementedError("the knowledge service emits no event, so the book taps nothing")

    def close_tap(self) -> None:
        raise NotImplementedError("the knowledge service emits no event, so the book taps nothing")
