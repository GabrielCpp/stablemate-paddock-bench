"""The calls that write and read what was said on a ticket and what changed on it."""

from ostler.book import Answer, Code, Rpc, STATUS

from ...shared.answers import NOT_SIGNED_IN
from ..model import actions
from .common import AUTH, CONVERT, HOST, RPC, SERVER, TICKET_REFUSED
from .shapes import COMMENT, COMMENT_PAGE, COMMENTS_ASKED, HISTORY_ASKED, HISTORY_PAGE, NOTE


class AddComment(Rpc):
    rpc = RPC + "AddComment"
    host = HOST
    auth = AUTH
    body = NOTE
    answers = (
        Answer(Code.OK, COMMENT, "the comment as written, with the people it mentions"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the comment is blank or longer than 4000 characters"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller cannot read the ticket, is a watcher and not a party, or is a customer writing an internal note"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "the ticket is closed or cancelled"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.AddComment", CONVERT + "commentToProto")
    does = ("Writes a comment on a ticket, or an internal note when an agent asks. A customer's reply to a ticket pending "
            "on them puts it back in progress.")
    carries = actions.AddComment


class ListComments(Rpc):
    rpc = RPC + "ListComments"
    host = HOST
    auth = AUTH
    body = COMMENTS_ASKED
    answers = (
        Answer(Code.OK, COMMENT_PAGE, "one page of the comments, oldest first; a customer or a watcher sees no internal note"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the page token is not one the service issued"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller cannot read the ticket"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.ListComments", CONVERT + "commentToProto", "repo://zeta/internal/pagination/pagination.go::Page")
    does = "Reads what was said on a ticket, a page at a time."
    carries = actions.ListComments


class ListHistory(Rpc):
    rpc = RPC + "ListHistory"
    host = HOST
    auth = AUTH
    body = HISTORY_ASKED
    answers = (
        Answer(Code.OK, HISTORY_PAGE, "one page of the changes, oldest first, one entry per field moved"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the page token is not one the service issued"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not staff"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.ListHistory", CONVERT + "historyToProto")
    does = "Reads who changed what on a ticket and when, for the desk."
    carries = actions.ListHistory


ALL = (AddComment, ListComments, ListHistory)
