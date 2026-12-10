"""evctl built from this checkout and run in a sandbox, signed in as Alice, against the local stack."""

from __future__ import annotations

import functools
import os
import subprocess
import tempfile
from pathlib import Path

from ostler.book import CommandSurface, Environment, Seed
from ostler.book.errors import BookError

from ..events.cast import ALICE
from ..events.surface import EventsApi

REPO = Path(__file__).resolve().parents[2]


@functools.cache
def built() -> str:
    """The folder holding evctl, built once per run from the checkout."""
    folder = tempfile.mkdtemp(prefix="evctl-")
    done = subprocess.run(["go", "build", "-o", os.path.join(folder, "evctl"), "."], cwd=REPO / "evctl",
                          capture_output=True, text=True, check=False)
    if done.returncode:
        raise BookError(f"evctl did not build: {done.stderr.strip()}")
    return folder


class EvctlCli(CommandSurface):
    def __init__(self, environment: Environment):
        api = EventsApi(environment)
        super().__init__(Seed(name="evctl"), {
            "PATH": f"{built()}{os.pathsep}{os.environ.get('PATH', '')}",
            "EVCTL_API_URL": environment.address("api"),
            "EVCTL_TOKEN": api.signed_in(ALICE.identity, api.sign_in.alice),
            "AWS_REGION": "us-east-1", "AWS_ACCESS_KEY_ID": "emulator", "AWS_SECRET_ACCESS_KEY": "emulator",
        })
