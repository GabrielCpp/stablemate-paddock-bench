"""The attachment service as a surface. Every call goes out through `grpcurl` with the caller's token, which the stack's
identity provider signs for each standing account on request.

The surface also does what the uploader's browser does: it keeps the upload URL each StartUpload answered and puts the
file's bytes there when the file arrives. As it learns of an attachment it adds the attachment to its one watch read, a
list by id that an agent makes, so after every step the run compares every attachment the world made. `restore()` makes
nothing and removes nothing: it forgets the URLs and empties the watch."""

from __future__ import annotations

import os
import shutil
import urllib.request
from typing import Any

from ostler.book import Actor, Arrange, Bearer, BookError, CannotArrange, Done, Environment, GrpcClient, GrpcSurface, Outcome, Signed
from ostler.book.http import Reply

from .endpoints import ListAttachments, StartUpload
from .fixtures import Listing
from .model.cast import ALEX, CAST
from .model.records import AttachmentRecord
from .outside import TheFileArrives


def grpcurl() -> str:
    return os.environ.get("GRPCURL") or shutil.which("grpcurl") or os.path.expanduser("~/go/bin/grpcurl")


class AttachmentApi(GrpcSurface):
    name = "attachment"

    def __init__(self, environment: Environment):
        address = environment.address("attachment")
        super().__init__(GrpcClient(address, hosts={"attachment": address}, binary=grpcurl()))
        self.identity = environment.address("oidc").rstrip("/")
        for actor in CAST:
            self.client.hold(actor, Bearer(), Signed(self._signer(actor)))
        self.urls: dict[str, str] = {}
        self.made: list[str] = []

    def _signer(self, actor: Actor):
        def sign_in() -> str:
            with urllib.request.urlopen(f"{self.identity}/tokens/{actor.handle}", timeout=10) as answer:
                return answer.read().decode().strip()

        return sign_in

    def restore(self) -> None:
        self.urls = {}
        self.made = []
        self.watch = ()

    def send(self, call: Any) -> Reply:
        reply = super().send(call)
        if isinstance(call, StartUpload) and reply.refusal is None:
            upload = call.input()
            model_id = getattr(upload, "attachment_id", None)
            if model_id:
                issued = reply.body["attachment"]["id"]
                self.client.ids.learn(AttachmentRecord, model_id, issued)
                self.urls[model_id] = reply.body["upload_url"]
                if model_id not in self.made:
                    self.made.append(model_id)
                self.watch = (ListAttachments(Listing(ids=tuple(self.made)), by=ALEX),)
        return reply

    def perform(self, step: Any) -> Outcome:
        if isinstance(step, TheFileArrives):
            upload = step.input()
            url = self.urls.get(getattr(upload, "attachment_id", None) or "")
            if url is None:
                raise CannotArrange(f"no upload URL is known for {upload}")
            request = urllib.request.Request(url, data=b"x" * upload.bytes_sent, method="PUT")
            with urllib.request.urlopen(request, timeout=10) as answer:
                if answer.status != 200:
                    raise BookError(f"the bucket answered {answer.status} to the upload of {upload}")
            return Done(self.rows(), ())
        return super().perform(step)

    def express(self, request: Any, outcome: Done) -> tuple[object, ...]:
        """An outside event answers nothing: the file lands, and only the watch shows what changed."""
        if isinstance(request, Arrange):
            return ()
        return super().express(request, outcome)
