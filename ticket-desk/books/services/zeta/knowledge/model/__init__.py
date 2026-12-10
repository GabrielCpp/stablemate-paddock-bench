"""The knowledge service's model: the records it keeps, the state that holds them, what each call does to them and
the rules those calls check. Nothing here knows gRPC; the endpoints carry these actions."""

from .records import ArticleRecord, RatingRecord, TicketLinkRecord, TicketRef, Topic
from .state import Knowledge, Serving

__all__ = ["ArticleRecord", "Knowledge", "RatingRecord", "Serving", "TicketLinkRecord", "TicketRef", "Topic"]
