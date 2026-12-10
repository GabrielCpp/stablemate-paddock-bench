"""How the service pages a list: an offset written as `o:<n>` in unpadded url-safe base64, 25 to a page unless the
caller asks for between 1 and 100. A request token is built here, from the same function, and never written by hand."""

from __future__ import annotations

import base64
import binascii
import re
from typing import Sequence, TypeVar

T = TypeVar("T")

DEFAULT_SIZE = 25
MAX_SIZE = 100
_NUMBER = re.compile(r"[+-]?[0-9]+")


def size(requested: int | None) -> int:
    n = requested or 0
    if n <= 0:
        return DEFAULT_SIZE
    return min(n, MAX_SIZE)


def token_for(offset: int) -> str:
    return base64.urlsafe_b64encode(f"o:{offset}".encode()).rstrip(b"=").decode()


def offset(token: str | None) -> int | None:
    """The offset a token names, 0 for none, or None when the service refuses the token."""
    if not token:
        return 0
    if "=" in token:
        return None
    try:
        raw = base64.b64decode(token + "=" * (-len(token) % 4), altchars=b"-_", validate=True).decode()
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return None
    if not raw.startswith("o:"):
        return None
    number = raw[2:]
    if not _NUMBER.fullmatch(number):
        return None
    n = int(number)
    return n if n >= 0 else None


def page(items: Sequence[T], requested: int | None, token: str | None) -> tuple[tuple[T, ...], str]:
    start = offset(token) or 0
    limit = size(requested)
    if start >= len(items):
        return (), ""
    end = start + limit
    if end >= len(items):
        return tuple(items[start:]), ""
    return tuple(items[start:end]), token_for(end)
