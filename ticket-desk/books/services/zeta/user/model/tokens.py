"""The page token of the profile list, made as the service makes it: the offset of the next page,
written `o:<n>` in unpadded URL-safe base64. A list's next page starts where the last one ended."""

from __future__ import annotations

import base64
import binascii

DEFAULT_SIZE = 25
MAX_SIZE = 100


def token_for(offset: int) -> str:
    return base64.urlsafe_b64encode(f"o:{offset}".encode()).decode().rstrip("=")


def offset_of(token: str | None) -> int | None:
    """The offset a token stands for, 0 for no token, None for a token the service refuses."""
    if not token:
        return 0
    if "=" in token:
        return None
    try:
        raw = base64.b64decode(token + "=" * (-len(token) % 4), altchars=b"-_", validate=True).decode()
    except (binascii.Error, ValueError):
        return None
    if not raw.startswith("o:"):
        return None
    try:
        n = int(raw[2:])
    except ValueError:
        return None
    return n if n >= 0 else None


def size_of(requested: int | None) -> int:
    if not requested or requested <= 0:
        return DEFAULT_SIZE
    return min(requested, MAX_SIZE)


def paged(items: tuple, size: int | None, token: str | None) -> tuple[tuple, str]:
    """One page of the items and the token of the next, empty on the last page."""
    offset = offset_of(token) or 0
    limit = size_of(size)
    if offset >= len(items):
        return (), ""
    end = offset + limit
    if end >= len(items):
        return items[offset:], ""
    return items[offset:end], token_for(end)
