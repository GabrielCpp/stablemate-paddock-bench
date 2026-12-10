"""What a caller sends the asset service."""

from .assets import (Asset, Filter, Search, at, handed_to, laptop, licence, looking_for, monitor, next_page, on, page,
                     retired_for, under_ticket)

__all__ = ["Asset", "Filter", "Search", "laptop", "monitor", "licence", "on", "handed_to", "under_ticket", "retired_for",
           "page", "at", "looking_for", "next_page"]
