"""What a caller hands the ticket service: the request messages, as fixtures a journey composes in one line. The
records the service keeps are in `model/`."""

from .query import Mine, Query, Search, filed_under, search
from .requests import (ArticleLink, AssetLink, Assignment, Cancellation, Edit, Mask, Move, Note, Paging, SlaState, SlaSync,
                       Target, Watch, article, asset, assign, cancel, comment, edit, internal_note, move, paging, sync,
                       target, watch)
from .ticket import (Ticket, for_customer, long_title, minor, plain, raised, software, tagged, ticket, uncategorised,
                     untitled, urgent, with_assets)

__all__ = ["ArticleLink", "AssetLink", "Assignment", "Cancellation", "Edit", "Mask", "Mine", "Move", "Note", "Paging", "Query",
           "Search", "SlaState", "SlaSync", "Target", "Ticket", "Watch", "article", "asset", "assign", "cancel", "comment",
           "edit", "filed_under", "for_customer", "internal_note", "long_title", "minor", "move", "paging", "plain", "raised",
           "search", "software", "sync", "tagged", "target", "ticket", "uncategorised", "untitled", "urgent", "watch",
           "with_assets"]
