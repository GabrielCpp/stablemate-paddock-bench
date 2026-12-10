"""The calls of `asset.v1.AssetService`, one `Rpc` each. Every call carries a bearer token; the
service's own `serve` command starts the server that answers them."""

from ostler.book import Answer, Bearer, Code, Rpc, STATUS

from ..model import actions
from .shapes import (ASSET, ASSETS, ASSIGN, BAD_TOKEN, EDIT, GET_ASSET, HISTORY, HISTORY_PAGE, LIST, NEW_ASSET, NOT_FOUND,
                     NOT_SIGNED_IN, REPAIR, RETIRE, SEARCH, STAFF_ONLY, UNASSIGN, WRONG_STATUS)

SERVICE = "asset.v1.AssetService/"
SERVER = "asset/server/server.go::"
WIRING = ("asset/app/commands.go::NewRootCmd", "asset/app/container.go::NewContainer",
          "asset/app/container.go::Container.ServeRunner", SERVER + "New", SERVER + "Server.Register")
ANSWER = (SERVER + "result", SERVER + "toProto", SERVER + "stamp")
LISTED = (SERVER + "pageToProto", SERVER + "toProto", SERVER + "stamp")


class CreateAsset(Rpc):
    rpc = SERVICE + "CreateAsset"
    host = "asset"
    auth = (Bearer(),)
    body = NEW_ASSET
    answers = (
        Answer(Code.OK, ASSET, "the new asset, in stock and held by nobody", creates="id"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the tag is blank, the kind is left out, or a text is over 500 bytes"),
        STAFF_ONLY,
        Answer(Code.FAILED_PRECONDITION, STATUS, "another asset carries this tag, in any case"),
        NOT_SIGNED_IN,
    )
    does = "Brings a new asset into the inventory. Staff only. The tag is trimmed and must be new to the inventory in any case."
    source = (SERVER + "Server.CreateAsset", SERVER + "kindFromProto", SERVER + "timePtr", *ANSWER, *WIRING)
    carries = actions.AddAsset


class GetAsset(Rpc):
    rpc = SERVICE + "GetAsset"
    host = "asset"
    auth = (Bearer(),)
    body = GET_ASSET
    answers = (
        Answer(Code.OK, ASSET, "the asset"),
        NOT_FOUND,
        Answer(Code.PERMISSION_DENIED, STATUS, "a customer asks for an asset they do not hold"),
        NOT_SIGNED_IN,
    )
    does = "Reads one asset. Staff read any asset; anyone else reads only what they hold."
    source = (SERVER + "Server.GetAsset", *ANSWER, *WIRING)
    carries = actions.ReadAsset


class UpdateAsset(Rpc):
    rpc = SERVICE + "UpdateAsset"
    host = "asset"
    auth = (Bearer(),)
    body = EDIT
    answers = (Answer(Code.OK, ASSET, "the asset as it now stands; unchanged when nothing sent differs"), NOT_FOUND,
               STAFF_ONLY, WRONG_STATUS, NOT_SIGNED_IN)
    does = ("Corrects an asset's model, serial, place, warranty end or notes. Staff only. A field left out or sent empty "
            "keeps its value, so no field can be cleared; a retired asset is refused. Each field that moved is written to the history.")
    source = (SERVER + "Server.UpdateAsset", SERVER + "timePtr", *ANSWER, *WIRING)
    carries = actions.EditAsset


class RetireAsset(Rpc):
    rpc = SERVICE + "RetireAsset"
    host = "asset"
    auth = (Bearer(),)
    body = RETIRE
    answers = (Answer(Code.OK, ASSET, "the asset, retired and held by nobody"), NOT_FOUND, STAFF_ONLY, WRONG_STATUS,
               NOT_SIGNED_IN)
    does = "Takes an asset out of service for good, from any status but retired. Staff only. The holder lets go, and a reason replaces the notes."
    source = (SERVER + "Server.RetireAsset", *ANSWER, *WIRING)
    carries = actions.RetireAsset


class ListAssets(Rpc):
    rpc = SERVICE + "ListAssets"
    host = "asset"
    auth = (Bearer(),)
    body = LIST
    answers = (Answer(Code.OK, ASSETS, "one page of the assets the filters keep"), BAD_TOKEN, STAFF_ONLY, NOT_SIGNED_IN)
    does = ("Lists the inventory a page at a time, in the order of the tags. Staff only. Each filter left out keeps everything; "
            "a holder or a place that matches nothing lists nothing.")
    source = (SERVER + "Server.ListAssets", SERVER + "kindFromProto", SERVER + "statusFromProto", *LISTED, *WIRING)
    carries = actions.ListInventory


class ListMyAssets(Rpc):
    rpc = SERVICE + "ListMyAssets"
    host = "asset"
    auth = (Bearer(),)
    answers = (Answer(Code.OK, ASSETS, "every asset the caller holds, on one page"), NOT_SIGNED_IN)
    does = "Lists what the caller holds, in the order of the tags, whatever their role. An asset in repair stays on its holder's list."
    source = (SERVER + "Server.ListMyAssets", *LISTED, *WIRING)
    carries = actions.ListMine


class SearchAssets(Rpc):
    rpc = SERVICE + "SearchAssets"
    host = "asset"
    auth = (Bearer(),)
    body = SEARCH
    answers = (Answer(Code.OK, ASSETS, "one page of the assets the word finds"), BAD_TOKEN, STAFF_ONLY, NOT_SIGNED_IN)
    does = "Looks for a word in the tags and serials, or at the start of the model names, in any case. Staff only."
    source = (SERVER + "Server.SearchAssets", *LISTED, *WIRING)
    carries = actions.SearchInventory


class AssignAsset(Rpc):
    rpc = SERVICE + "AssignAsset"
    host = "asset"
    auth = (Bearer(),)
    body = ASSIGN
    answers = (
        Answer(Code.OK, ASSET, "the asset, assigned to the person"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "no holder was named"),
        Answer(Code.NOT_FOUND, STATUS, "the user service knows no such person, or no asset has this id"),
        STAFF_ONLY,
        WRONG_STATUS,
        NOT_SIGNED_IN,
    )
    does = ("Hands an asset in stock, or already assigned, to a person the user service knows. Staff only. "
            "The holder is checked before the caller, and stored as it was typed.")
    source = (SERVER + "Server.AssignAsset", *ANSWER, *WIRING)
    carries = actions.AssignAsset


class UnassignAsset(Rpc):
    rpc = SERVICE + "UnassignAsset"
    host = "asset"
    auth = (Bearer(),)
    body = UNASSIGN
    answers = (Answer(Code.OK, ASSET, "the asset, back in stock and held by nobody"), NOT_FOUND, STAFF_ONLY, WRONG_STATUS,
               NOT_SIGNED_IN)
    does = "Takes an assigned asset back into stock. Staff only."
    source = (SERVER + "Server.UnassignAsset", *ANSWER, *WIRING)
    carries = actions.UnassignAsset


class MarkInRepair(Rpc):
    rpc = SERVICE + "MarkInRepair"
    host = "asset"
    auth = (Bearer(),)
    body = REPAIR
    answers = (Answer(Code.OK, ASSET, "the asset, in repair, still held by its holder"), NOT_FOUND, STAFF_ONLY,
               WRONG_STATUS, NOT_SIGNED_IN)
    does = "Sends an asset in stock or assigned to repair, under a ticket. Staff only. The holder keeps it on record."
    source = (SERVER + "Server.MarkInRepair", *ANSWER, *WIRING)
    carries = actions.SendToRepair


class MarkRepaired(Rpc):
    rpc = SERVICE + "MarkRepaired"
    host = "asset"
    auth = (Bearer(),)
    body = REPAIR
    answers = (Answer(Code.OK, ASSET, "the asset, assigned again when it has a holder, else in stock"), NOT_FOUND,
               STAFF_ONLY, WRONG_STATUS, NOT_SIGNED_IN)
    does = "Brings an asset back from repair: to its holder when it has one, else to stock. Staff only."
    source = (SERVER + "Server.MarkRepaired", *ANSWER, *WIRING)
    carries = actions.BackFromRepair


class ListAssetHistory(Rpc):
    rpc = SERVICE + "ListAssetHistory"
    host = "asset"
    auth = (Bearer(),)
    body = HISTORY_PAGE
    answers = (Answer(Code.OK, HISTORY, "one page of the asset's history"), NOT_FOUND, BAD_TOKEN, STAFF_ONLY,
               NOT_SIGNED_IN)
    does = "Reads what changed on an asset, newest first, a page at a time. Staff only. Creating an asset writes no entry."
    source = (SERVER + "Server.ListAssetHistory", *WIRING)
    carries = actions.ReadHistory


ALL = (CreateAsset, GetAsset, UpdateAsset, RetireAsset, ListAssets, ListMyAssets, SearchAssets, AssignAsset, UnassignAsset,
       MarkInRepair, MarkRepaired, ListAssetHistory)
