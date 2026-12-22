from ostler.servicebook import Answer, Endpoint, Field, Listed, Nothing, Opaque
from services.third_party.company_sign_in.actors import customer


class Inbox(Answer, code=200):
    items: list[dict]
    nextPageToken: str
    unreadCount: int


class ListNotifications(Endpoint):
    """Lists what happened to the tickets of a person, the newest first."""

    route = "GET /v1/notifications"
    by = customer
    headers = {"Authorization": customer}
    takes = {"page_size": Field(int, required=False)}
    source = "mobile-gateway/service/more.go::ListNotifications"

    def result(self) -> Inbox:
        return Inbox(items=Listed({"id": Field(str)}), nextPageToken=Field(str), unreadCount=Field(int))


class DeviceKnown(Answer, code=200, shape={}):
    pass


class RegisterDevice(Endpoint):
    """Tells where to push the notifications of a person."""

    route = "POST /v1/devices"
    by = customer
    headers = {"Authorization": customer}
    takes = {"platform": Field(str, one_of=("android", "ios")), "pushToken": Opaque(), "appVersion": Field(str)}
    source = "mobile-gateway/service/more.go::RegisterDevice"

    def result(self) -> tuple[DeviceKnown, Nothing]:
        return DeviceKnown(), Nothing("no push reaches an emulator")
