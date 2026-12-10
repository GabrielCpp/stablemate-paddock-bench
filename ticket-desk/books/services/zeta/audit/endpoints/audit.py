"""The three calls of `audit.v1.AuditService`."""

from __future__ import annotations

from ostler.book import STATUS, Answer, Bearer, Code, Rpc

from ..model import actions
from .shapes import EVENT, EXPORT_REQUEST, GET_REQUEST, LIST_REQUEST, NO_DIRECTORY, NOT_AN_ADMIN, NOT_SIGNED_IN, PAGE

SERVER = "audit/server/server.go::"
SERVING = (SERVER + "New", SERVER + "Server.Register", SERVER + "toProto", SERVER + "moment",
           "audit/app/container.go::Container.ServeRunner", "audit/app/container.go::NewContainer",
           "audit/app/commands.go::NewRootCmd", "proto/audit/v1/audit.proto")


class ListAuditEvents(Rpc):
    rpc = "audit.v1.AuditService/ListAuditEvents"
    host = "audit"
    auth = (Bearer(),)
    body = LIST_REQUEST
    answers = (
        Answer(Code.OK, PAGE, "the page of events the filters keep, oldest first"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the page token is not one the service issued"),
        NOT_AN_ADMIN,
        NOT_SIGNED_IN,
        NO_DIRECTORY,
    )
    source = (SERVER + "Server.ListAuditEvents",) + actions.LIST_SOURCE + SERVING
    does = ("Lists audit events a page at a time. An object named by its kind and id is read at any age, as is an "
            "actor's trail; any other list reads a window that ends now and spans seven days unless from and to bound it.")
    carries = actions.ListEvents


class GetAuditEvent(Rpc):
    rpc = "audit.v1.AuditService/GetAuditEvent"
    host = "audit"
    auth = (Bearer(),)
    body = GET_REQUEST
    answers = (
        Answer(Code.OK, EVENT, "the event"),
        Answer(Code.NOT_FOUND, STATUS, "the object named has no event of that id"),
        NOT_AN_ADMIN,
        NOT_SIGNED_IN,
        NO_DIRECTORY,
    )
    source = (SERVER + "Server.GetAuditEvent",) + actions.ReadEvent.source + SERVING
    does = "Reads one audit event, looked up among the events of the object it is about."
    carries = actions.ReadEvent


class ExportAuditEvents(Rpc):
    rpc = "audit.v1.AuditService/ExportAuditEvents"
    host = "audit"
    auth = (Bearer(),)
    body = EXPORT_REQUEST
    streams = "answer"
    answers = (Answer(Code.OK, EVENT, "each event of the window, oldest first, one message each"), NOT_AN_ADMIN,
               NOT_SIGNED_IN, NO_DIRECTORY)
    source = (SERVER + "Server.ExportAuditEvents",) + actions.ExportEvents.source + SERVING
    does = "Streams every event of a window, seven days up to now unless from and to bound it. Only an admin may."
    carries = actions.ExportEvents


ALL = (ListAuditEvents, GetAuditEvent, ExportAuditEvents)
