"""What runs: the viewer's two commands, each on its own, and the web service."""

from __future__ import annotations

from ostler.book import Grant, Runtime

from .roles import HandlerRole, ServerRole
from .store import EventsQueue, EventsTable


class ViewerServer(Runtime):
    """Runs `viewer serve`, the API. Only the other deployments reach it."""

    host = "viewer"
    name = "viewer-serve"
    runs_as = ServerRole
    reaches = (EventsTable,)
    source = ("infra/deploy.tf",)


class ViewerHandler(Runtime):
    """Runs `viewer handle`, which stores the events the queue holds. Nothing calls it."""

    host = "viewer"
    name = "viewer-handle"
    runs_as = HandlerRole
    reaches = (EventsQueue, EventsTable)
    source = ("infra/deploy.tf",)


class WebServer(Runtime):
    """Runs the web service. It is the one deployment with a public address, and it holds no role."""

    host = "web"
    name = "web"
    grants = (Grant("anyone", "reach its public address"),)
    source = ("infra/deploy.tf",)
