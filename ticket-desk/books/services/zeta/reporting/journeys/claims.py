"""What a journey can claim of a report the shared environment fills: the parts that hold whatever else the
environment holds."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

BREAKDOWNS = ("by_status", "by_category", "by_priority", "by_team")


def stamp(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def counts_nothing(seen: Any) -> str | None:
    body = seen.body
    if body["total"] == 0 and not any(body[name] for name in BREAKDOWNS):
        return None
    return f"total {body['total']}, " + ", ".join(f"{name} {body[name]}" for name in BREAKDOWNS)


def adds_up(seen: Any) -> str | None:
    body = seen.body
    wrong = [f"{name} sums to {sum(body[name].values())}" for name in BREAKDOWNS if sum(body[name].values()) != body["total"]]
    return None if not wrong else f"total {body['total']} but " + ", ".join(wrong)


def period_is(start: str, end: str) -> Callable[[Any], str | None]:
    def holds(seen: Any) -> str | None:
        period = seen.body["period"]
        if stamp(period["from"]) == stamp(start) and stamp(period["to"]) == stamp(end):
            return None
        return f"period {period['from']} to {period['to']}"

    return holds


def ends_at(end: str) -> Callable[[Any], str | None]:
    def holds(seen: Any) -> str | None:
        to = seen.body["period"]["to"]
        return None if stamp(to) == stamp(end) else f"the window ends {to}"

    return holds


def thirty_days(seen: Any) -> str | None:
    period = seen.body["period"]
    span = stamp(period["to"]) - stamp(period["from"])
    return None if span == timedelta(days=30) else f"the window spans {span}"


def no_teams(seen: Any) -> str | None:
    return None if seen.body["teams"] == [] else f"teams {seen.body['teams']}"


def payload_keys(*keys: str) -> Callable[[Any], str | None]:
    def holds(seen: Any) -> str | None:
        payload = json.loads(seen.body["payload_json"])
        found = sorted(payload) if isinstance(payload, dict) else type(payload).__name__
        return None if isinstance(payload, dict) and set(keys) <= set(payload) else f"payload holds {found}"

    return holds


def payload_is_a_list(seen: Any) -> str | None:
    payload = json.loads(seen.body["payload_json"])
    return None if isinstance(payload, list) else f"payload is a {type(payload).__name__}"
