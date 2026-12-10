"""The calls that attach people, assets and articles to a ticket, and the one the SLA service writes its clock with."""

from ostler.book import Answer, Code, Rpc, STATUS

from ...shared.answers import NOT_SIGNED_IN
from ..model import actions
from .common import AUTH, CONVERT, HOST, RPC, SERVER, TICKET_REFUSED
from .shapes import ARTICLE_LINK, ASSET_LINK, SYNC, SYNCED, TICKET, WATCH

AGENTS_ONLY = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is not staff")


class AddWatcher(Rpc):
    rpc = RPC + "AddWatcher"
    host = HOST
    auth = AUTH
    body = WATCH
    answers = (
        Answer(Code.OK, TICKET, "the ticket with the person among its watchers, once"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller cannot read the ticket, or is not staff and names someone else"),
        Answer(Code.NOT_FOUND, STATUS, "no ticket has this id, or the user service knows nobody by the user id"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.AddWatcher",)
    does = "Lets a person follow a ticket. A reader adds herself; the desk adds anyone the user service knows."
    carries = actions.AddWatcher


class RemoveWatcher(Rpc):
    rpc = RPC + "RemoveWatcher"
    host = HOST
    auth = AUTH
    body = WATCH
    answers = (
        Answer(Code.OK, TICKET, "the ticket without the person among its watchers"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller cannot read the ticket, or is not staff and names someone else"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.RemoveWatcher",)
    does = "Stops a person following a ticket; removing someone who does not follow it changes nothing they see."
    carries = actions.RemoveWatcher


class LinkAsset(Rpc):
    rpc = RPC + "LinkAsset"
    host = HOST
    auth = AUTH
    body = ASSET_LINK
    answers = (
        Answer(Code.OK, TICKET, "the ticket with the asset linked, once"),
        AGENTS_ONLY,
        Answer(Code.NOT_FOUND, STATUS, "no ticket has this id, or the asset service has no such asset"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.LinkAsset",)
    does = "Links an asset the asset service knows to a ticket."
    carries = actions.LinkAsset


class UnlinkAsset(Rpc):
    rpc = RPC + "UnlinkAsset"
    host = HOST
    auth = AUTH
    body = ASSET_LINK
    answers = (
        Answer(Code.OK, TICKET, "the ticket without the asset"),
        AGENTS_ONLY,
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.UnlinkAsset",)
    does = "Takes an asset off a ticket, without asking the asset service."
    carries = actions.UnlinkAsset


class LinkArticle(Rpc):
    rpc = RPC + "LinkArticle"
    host = HOST
    auth = AUTH
    body = ARTICLE_LINK
    answers = (
        Answer(Code.OK, TICKET, "the ticket with the article linked, once"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "no article id was sent"),
        AGENTS_ONLY,
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.LinkArticle",)
    does = "Links a knowledge article to a ticket. The id is kept as sent; the service does not ask the knowledge service."
    carries = actions.LinkArticle


class SyncSla(Rpc):
    rpc = RPC + "SyncSla"
    host = HOST
    auth = AUTH
    body = SYNC
    answers = (
        Answer(Code.OK, SYNCED, "the ticket holding the clock state sent, its last change time left as it was"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller is a person, not a service"),
        *TICKET_REFUSED,
    )
    source = (SERVER + "Server.SyncSla", CONVERT + "slaToProto")
    does = ("The SLA service writes the clock state it computed onto the ticket. The write is quiet: it leaves the "
            "ticket's last change time and its history alone.")
    carries = actions.SyncSla


ALL = (AddWatcher, RemoveWatcher, LinkAsset, UnlinkAsset, LinkArticle, SyncSla)
