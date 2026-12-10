"""The asset service as a surface. Every call goes out through `grpcurl`, which reads the service
by reflection. Each standing account signs in at the identity provider's token page, which hands
out a fifteen-minute token for a seeded login."""

from __future__ import annotations

import os
import shutil
import urllib.request

from ostler.book import Bearer, BookError, Environment, GrpcClient, GrpcSurface, Signed

from .model.cast import CAST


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


class AssetApi(GrpcSurface):
    name = "asset"

    def __init__(self, environment: Environment):
        asset = environment.address("asset")
        super().__init__(GrpcClient(asset, hosts={"asset": asset}, binary=_grpcurl()))
        provider = environment.address("oidc")
        for actor in CAST:
            self.client.hold(actor, Bearer(), Signed(lambda login=actor.handle: _token(provider, login)))

    def restore(self) -> None:
        """The model starts with no asset, so nothing is put back: every cell makes the assets it
        acts on under a tag and a place of its own, and leaves every other asset as it found it."""
