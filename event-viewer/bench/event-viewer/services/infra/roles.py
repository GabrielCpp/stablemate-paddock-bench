"""The roles the deployments run as. Each holds only the calls its program makes."""

from __future__ import annotations

from ostler.book import Resource


class ServerRole(Resource):
    """What `viewer serve` runs as."""

    kind = "role"
    name = "event-viewer-serve"
    source = ("infra/access.tf",)


class HandlerRole(Resource):
    """What `viewer handle` runs as."""

    kind = "role"
    name = "event-viewer-handle"
    source = ("infra/access.tf",)


class StarterRole(Resource):
    """What the cluster uses to pull an image and write a log before a program starts."""

    kind = "role"
    name = "event-viewer-execution"
    source = ("infra/access.tf",)
