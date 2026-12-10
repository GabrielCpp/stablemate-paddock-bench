"""How the service pages a list: an offset written into an opaque token, twenty-five rows unless the caller asks for
fewer, never more than a hundred. The model pages its own rows the same way, so the token it issues names the same
offset as the app's."""

from __future__ import annotations

import base64
import binascii
from typing import Sequence, TypeVar

T = TypeVar("T")

DEFAULT_SIZE = 25
MAX_SIZE = 100

SOURCE = "internal/pagination/pagination.go"


def size_of(requested: int | None) -> int:
    if requested is None or requested <= 0:
        return DEFAULT_SIZE
    return min(requested, MAX_SIZE)


def token_for(offset: int) -> str:
    """The token the service hands back for the page that starts at `offset`."""
    return base64.urlsafe_b64encode(f"o:{offset}".encode()).decode().rstrip("=")


def offset_of(token: str | None) -> int | None:
    """The offset a token names, 0 for no token, None for a token the service did not issue."""
    if not token:
        return 0
    try:
        raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode()
    except (binascii.Error, ValueError, UnicodeDecodeError):
        return None
    if not raw.startswith("o:"):
        return None
    try:
        n = int(raw[2:])
    except ValueError:
        return None
    return n if n >= 0 else None


def page(rows: Sequence[T], size: int | None, token: str | None) -> tuple[tuple[T, ...], str]:
    offset = offset_of(token) or 0
    limit = size_of(size)
    if offset >= len(rows):
        return (), ""
    end = offset + limit
    if end >= len(rows):
        return tuple(rows[offset:]), ""
    return tuple(rows[offset:end]), token_for(end)
