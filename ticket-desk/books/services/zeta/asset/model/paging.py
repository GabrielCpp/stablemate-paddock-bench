"""How the service cuts a list into pages: a page token is the offset of the page's first item, written
as `o:<n>` in unpadded url-safe base64."""

from __future__ import annotations

import base64

DEFAULT_PAGE = 25
LARGEST_PAGE = 100


def page_token(offset: int) -> str:
    """The token of the page that starts at `offset`, as the service writes it."""
    return base64.urlsafe_b64encode(f"o:{offset}".encode()).decode().rstrip("=")


def offset_of(token: str | None) -> int | None:
    """Where the page a token names starts, or None when the service would not read it."""
    if not token:
        return 0
    try:
        raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode()
    except (ValueError, UnicodeDecodeError):
        return None
    if not raw.startswith("o:"):
        return None
    number = raw[2:]
    if not number.isdigit():
        return None
    return int(number)


def page_size(requested: int | None) -> int:
    if not requested or requested <= 0:
        return DEFAULT_PAGE
    return min(requested, LARGEST_PAGE)


def paged(items: list, requested: int | None, token: str | None) -> tuple[tuple, str | None]:
    offset = offset_of(token) or 0
    size = page_size(requested)
    if offset >= len(items):
        return (), None
    end = offset + size
    if end >= len(items):
        return tuple(items[offset:]), None
    return tuple(items[offset:end]), page_token(end)
