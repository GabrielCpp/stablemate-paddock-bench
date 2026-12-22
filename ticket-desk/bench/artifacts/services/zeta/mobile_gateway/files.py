from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Answer, Carries, Condition, Endpoint, Field, From, Nothing, Opaque
from services.third_party.company_sign_in.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials, NotAllowed, NotFound, NotNow
from services.zeta.mobile_gateway.finding import Clean, FindFile, Gone, Promised
from services.zeta.mobile_gateway.model.shelf import Attachment
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn

attachment = {
    "id": Attachment.id, "fileName": Attachment.fileName, "contentType": Field(str), "size": Field(str), "scanStatus": Field(str),
    "downloadable": Field(bool),
}


class UploadPromised(Answer, code=200):
    attachment: dict
    uploadUrl: str = Opaque(str, why="the store signs a new address each time")


class NoFileName(Answer, code=400, shape={"code": 3, "message": "file_name is required", "details": []}):
    pass


class WrongSize(Answer, code=400, shape={"code": 3, "message": Field(str), "details": []}):
    pass


class PromiseUpload(Endpoint):
    """Gives a phone the address where it sends a photo or a file, before the ticket exists."""

    route = "POST /v1/attachments:start"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"file_name": Field(str), "content_type": Field(str), "size": Field(str, example="2048")}
    caller: CheckCaller.Outcome = From(CheckCaller)
    file: Literal["a photo", "no name", "empty", "too big"] = Condition(
        {"a photo": Carries(file_name="printer.png", content_type="image/png", size="2048"),
         "no name": Carries(file_name="  ", content_type="image/png", size="2048"),
         "empty": Carries(file_name="printer.png", content_type="image/png", size="0"),
         "too big": Carries(file_name="printer.png", content_type="image/png", size="999999999")},
        code="attachment/service/service.go::StartUpload")
    source = "mobile-gateway/service/service.go::StartAttachmentUpload"

    def result(self) -> tuple[UploadPromised, Nothing] | NoFileName | WrongSize | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.file:
            case "no name":
                return NoFileName()
            case "empty" | "too big":
                return WrongSize()
            case "a photo":
                return UploadPromised(attachment=attachment), Nothing("the file is only a promise until it is sent")
            case _:
                assert_never(self.file)


class UploadDone(Answer, code=200, shape=attachment):
    pass


class FinishUpload(Endpoint):
    """Tells IT that the photo or the file has arrived, so that it is scanned."""

    route = "POST /v1/attachments/{attachment_id}:complete"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"attachment_id": Attachment.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    file: FindFile.Outcome = From(FindFile)
    source = "mobile-gateway/service/service.go::CompleteAttachmentUpload"

    def result(self) -> tuple[UploadDone, Nothing] | NotNow | NotFound | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.file:
            case Promised():
                return NotNow()
            case Gone():
                return NotFound()
            case Clean():
                return UploadDone(), Nothing("the file was there before")
            case _:
                assert_never(self.file)


class FileAddress(Answer, code=200):
    url: str = Opaque(str, why="the store signs a new address each time")


class OpenFile(Endpoint):
    """Gives the address a phone reads a file from, once the scan found it clean."""

    route = "GET /v1/attachments/{attachment_id}/url"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"attachment_id": Attachment.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    file: FindFile.Outcome = From(FindFile)
    source = "mobile-gateway/service/service.go::GetAttachmentUrl"

    def result(self) -> FileAddress | NotNow | NotFound | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.file:
            case Clean():
                return FileAddress()
            case Promised():
                return NotNow()
            case Gone():
                return NotFound()
            case _:
                assert_never(self.file)
