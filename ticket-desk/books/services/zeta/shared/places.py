"""Where the zeta stack listens. `make up` then `make seed` in the zeta repository start every service with
docker compose and fill the seed data; the ports are the ones `docker-compose.yml` publishes on the host. An address
can be moved with the variable the zeta `.env` uses for it."""

from __future__ import annotations

import os
import shutil

from ostler.book import Environment, Fresh, Stack

HOSTS = {
    "ticket": os.environ.get("TICKET_API_ADDR", "localhost:50051"),
}

OIDC_MOCK_URL = os.environ.get("OIDC_MOCK_URL", "http://localhost:9000")

SERVICE_TOKEN = os.environ.get("SERVICE_TOKEN", "fake-service-token-from-compose-0003")
"""The token a service presents to another, which every API reads as the system role. The default is the value the
zeta `docker-compose.yml` hands its services."""

GRPCURL = shutil.which("grpcurl") or os.path.expanduser("~/go/bin/grpcurl")
"""grpcurl sends every call; `go install github.com/fullstorydev/grpcurl/cmd/grpcurl@latest` puts it in ~/go/bin."""

LOCAL = Environment("local", dict(HOSTS))


def stack(log_dir: str) -> Stack:
    """The stack runs under docker compose outside the book, so ostler starts nothing. `make reset` in the zeta
    repository empties every store and loads the sample data without a restart."""
    return Stack((), log_dir, fresh=Fresh(("make", "reset"), cwd="repo://zeta"))
