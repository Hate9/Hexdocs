#!/usr/bin/env python3
"""Download the pack's Hex Casting addon jars and unpack their resources into mods/.

hexdoc reads book entries, lang files, recipes, models and textures from
`mods/<modid>/{assets,data}`, so the docs match the exact versions the modpack ships.
The unpacked files are committed because the rendered site links textures to this
repository on raw.githubusercontent.com. Rerun this after editing pack.toml.
"""

from __future__ import annotations

import hashlib
import shutil
import sys
import urllib.request
import zipfile

from _pack import JARS, ROOT, load_pack

MODS = ROOT / "mods"
SKIP_SUFFIXES = (".ogg",)


def sha512(path) -> str:
    h = hashlib.sha512()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def download(mod: dict) -> bool:
    dest = JARS / mod["jar"]
    if dest.is_file() and sha512(dest) == mod["sha512"]:
        return True
    print(f"download {mod['jar']}")
    request = urllib.request.Request(mod["url"], headers={"User-Agent": "hexdoc-pack-docs"})
    with urllib.request.urlopen(request) as response, open(dest, "wb") as f:
        shutil.copyfileobj(response, f)
    if sha512(dest) != mod["sha512"]:
        dest.unlink()
        print(f"error: hash mismatch for {mod['jar']}", file=sys.stderr)
        return False
    return True


def unpack(mod: dict) -> int:
    dest = MODS / mod["modid"]
    shutil.rmtree(dest, ignore_errors=True)
    count = 0
    with zipfile.ZipFile(JARS / mod["jar"]) as jar:
        for info in jar.infolist():
            name = info.filename
            if info.is_dir() or not name.startswith(("assets/", "data/")):
                continue
            if name.endswith(SKIP_SUFFIXES):
                continue
            jar.extract(info, dest)
            count += 1
    return count


def main() -> int:
    JARS.mkdir(parents=True, exist_ok=True)
    for mod in load_pack()["mod"]:
        if not download(mod):
            return 1
        # Hex Casting itself comes from the hexdoc-hexcasting package instead
        if "source" in mod:
            print(f"unpack   {mod['modid']}: {unpack(mod)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
