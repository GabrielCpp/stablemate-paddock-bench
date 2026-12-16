"""A Go program of this repository, built from the checkout and run in a sandbox."""

from __future__ import annotations

import functools
import os
import subprocess
import tempfile
from pathlib import Path

from ostler.book import CommandSurface, Seed
from ostler.book.errors import BookError

REPO = Path(__file__).resolve().parents[2]


@functools.cache
def built(name: str) -> str:
    """The folder holding the program, built once per run from the checkout."""
    folder = tempfile.mkdtemp(prefix=f"{name}-")
    done = subprocess.run(["go", "build", "-o", os.path.join(folder, name), "."], cwd=REPO / name,
                          capture_output=True, text=True, check=False)
    if done.returncode:
        raise BookError(f"{name} did not build: {done.stderr.strip()}")
    return folder


def program(name: str, settings: dict[str, str]) -> CommandSurface:
    """The program typed at a prompt with these settings and no others."""
    return CommandSurface(Seed(name=name), {"PATH": f"{built(name)}{os.pathsep}{os.environ.get('PATH', '')}", **settings})
