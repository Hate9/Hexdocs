"""Shared helpers for the scripts in this directory."""

from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "src" / "hexdoc_maysmagic"
BUILD = ROOT / "build"
JARS = BUILD / "jars"
SOURCES = BUILD / "sources"


def load_pack() -> dict:
    with open(PACKAGE / "pack.toml", "rb") as f:
        return tomllib.load(f)
