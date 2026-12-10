"""The calls of notifications.v1.NotificationsService, one Rpc class each."""

from __future__ import annotations

from ostler.book import Answer, Bearer, Code, Rpc, STATUS

from ..model import actions
from ..model.records import APP, SHARED
from .shapes import (DEVICE, FORGET, INBOX, MARKED, MARKED_ALL, NOT_A_PERSON, NOT_SIGNED_IN, PAGE, PICK, REGISTER,
                     REQUESTED, SEND, UNREAD_INBOX)

SERVICE = "notifications.v1.NotificationsService/"
SERVER = APP + "server/server.go::"
GATE = (
    APP + "app/container.go::Container.ServeRunner",
    SERVER + "New",
    SERVER + "Server.Register",
    SHARED + "auth/interceptor.go::authenticate",
    SHARED + "auth/verifier.go::Verifier.Verify",
    SHARED + "grpcx/server.go::ToStatus",
)
LISTS = (SERVER + "toProto", SERVER + "listToProto")
BAD_TOKEN = Answer(Code.INVALID_ARGUMENT, STATUS, "the page token is not one the service issued")


class SendNotification(Rpc):
    rpc = SERVICE + "SendNotification"
    host = "notifications"
    auth = (Bearer(),)
    body = SEND
    answers = (
        Answer(Code.OK, REQUESTED, "the event is on the bus; the dispatcher notifies the recipients after the answer"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "no recipient, no kind or no title"),
        Answer(Code.PERMISSION_DENIED, STATUS, "the caller is a person, not a service"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.SendNotification", *GATE)
    does = ("Publishes notification.requested for the recipients and answers with the event's id. Only a caller holding "
            "the service token may send, and the request's actor_id is never read: the actor is the calling service.")
    carries = actions.RequestNotification


class ListNotifications(Rpc):
    rpc = SERVICE + "ListNotifications"
    host = "notifications"
    auth = (Bearer(),)
    body = PAGE
    answers = (Answer(Code.OK, INBOX, "one page of the caller's notifications, newest first"), BAD_TOKEN,
               NOT_A_PERSON, NOT_SIGNED_IN)
    source = (SERVER + "Server.ListNotifications", *LISTS, *GATE)
    does = "Reads a page of the caller's own notifications, read and unread, newest first."
    carries = actions.ReadInbox


class ListUnread(Rpc):
    rpc = SERVICE + "ListUnread"
    host = "notifications"
    auth = (Bearer(),)
    body = PAGE
    answers = (Answer(Code.OK, UNREAD_INBOX, "one page of the caller's unread notifications, newest first, and how "
                                             "many are unread in all"), BAD_TOKEN, NOT_A_PERSON, NOT_SIGNED_IN)
    source = (SERVER + "Server.ListUnread", *LISTS, *GATE)
    does = "Reads a page of the caller's unread notifications, newest first, with the count of all of them."
    carries = actions.ReadUnread


class MarkRead(Rpc):
    rpc = SERVICE + "MarkRead"
    host = "notifications"
    auth = (Bearer(),)
    body = PICK
    answers = (Answer(Code.OK, MARKED, "the named notifications of the caller's that were unread are read now"),
               NOT_A_PERSON, NOT_SIGNED_IN)
    source = (SERVER + "Server.MarkRead", *GATE)
    does = ("Marks the named notifications read. An id that names someone else's notification, or one already read, "
            "is passed over and not counted.")
    carries = actions.MarkSomeRead


class MarkAllRead(Rpc):
    rpc = SERVICE + "MarkAllRead"
    host = "notifications"
    auth = (Bearer(),)
    answers = (Answer(Code.OK, MARKED_ALL, "every notification of the caller's is read now"), NOT_A_PERSON,
               NOT_SIGNED_IN)
    source = (SERVER + "Server.MarkAllRead", *GATE)
    does = "Marks every unread notification of the caller's read and answers how many it marked."
    carries = actions.MarkEverythingRead


class RegisterDevice(Rpc):
    rpc = SERVICE + "RegisterDevice"
    host = "notifications"
    auth = (Bearer(),)
    body = REGISTER
    answers = (
        Answer(Code.OK, DEVICE, "the phone is the caller's now; a token they registered before takes the new platform "
                                "and version"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "a platform other than android or ios, or no push token"),
        NOT_A_PERSON,
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.RegisterDevice", *GATE)
    does = ("Registers one of the caller's phones for push. From then on every notification whose kind their "
            "preferences push goes out on push too.")
    carries = actions.RegisterPhone


class UnregisterDevice(Rpc):
    rpc = SERVICE + "UnregisterDevice"
    host = "notifications"
    auth = (Bearer(),)
    body = FORGET
    answers = (Answer(Code.OK, None, "the caller has no phone of that token any more"), NOT_A_PERSON, NOT_SIGNED_IN)
    source = (SERVER + "Server.UnregisterDevice", *GATE)
    does = ("Removes one of the caller's phones. A token the caller never registered answers OK and removes nothing, "
            "even when it is someone else's.")
    carries = actions.ForgetPhone


class StreamNotifications(Rpc):
    rpc = SERVICE + "StreamNotifications"
    host = "notifications"
    auth = (Bearer(),)
    streams = "answer"
    source = (SERVER + "Server.StreamNotifications", APP + "service/service.go::Service.Subscribe",
              APP + "service/service.go::Service.Since", *GATE)
    does = ("Streams each notification that reaches the caller's inbox after the stream opened, polled once a second, "
            "and a keepalive every 25 seconds. The service token is refused.")


ALL = (SendNotification, ListNotifications, ListUnread, MarkRead, MarkAllRead, RegisterDevice, UnregisterDevice,
       StreamNotifications)
