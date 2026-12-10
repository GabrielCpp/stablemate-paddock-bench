"""The reporting service as a gRPC surface. Every call goes out through `grpcurl`, which reads the service by
reflection, and each standing account signs in at the identity provider's token page. A schedule keeps firing for as
long as it is kept, so between cells and when the run stops the surface ends the schedules the run made, through the
service's own DeleteScheduledReport as the admin. It touches no schedule the run did not make."""

from __future__ import annotations

import os
import shutil
import urllib.request
from typing import Any

from ostler.book import Bearer, BookError, Code, Endpoint, Environment, GrpcClient, GrpcSurface, Signed

from .endpoints import CreateScheduledReport, DeleteScheduledReport
from .fixtures import Schedule
from .model.cast import ADMIN, CAST

READ_ALL = 60


def _grpcurl() -> str:
    found = shutil.which("grpcurl") or os.path.expanduser("~/go/bin/grpcurl")
    if not os.path.exists(found):
        raise BookError("grpcurl is not on PATH nor in ~/go/bin")
    return found


def _token(provider: str, login: str) -> str:
    try:
        with urllib.request.urlopen(f"{provider}/tokens/{login}", timeout=10) as answer:
            return answer.read().decode().strip()
    except OSError as failed:
        raise BookError(f"{provider} gave no token for {login}: {failed}") from failed


class ReportingDesk(GrpcSurface):
    name = "reporting"

    def __init__(self, environment: Environment):
        reporting = environment.address("reporting")
        super().__init__(GrpcClient(reporting, timeout=READ_ALL, hosts={"reporting": reporting}, binary=_grpcurl()))
        provider = environment.address("oidc")
        self.made: list[str] = []
        for actor in CAST:
            self.client.hold(actor, Bearer(), Signed(lambda login=actor.handle: _token(provider, login)))

    def learn(self, call: Endpoint, reply: Any) -> None:
        if isinstance(call, CreateScheduledReport) and reply.status is Code.OK and isinstance(reply.body, dict):
            self.made.append(str(reply.body["id"]))

    def restore(self) -> None:
        """Ends every schedule the run made, through DeleteScheduledReport as the admin, so none fires after its
        cell. A schedule a step already dropped answers NOT_FOUND, which changes nothing."""
        made, self.made = self.made, []
        for real in made:
            self.send(DeleteScheduledReport(Schedule(id=real), by=ADMIN))

    def stop(self) -> None:
        self.restore()
        super().stop()
