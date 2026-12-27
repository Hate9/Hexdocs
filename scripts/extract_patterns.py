#!/usr/bin/env python3
"""Extract pattern signatures from each addon's source code.

Jars hold everything the book needs except the stroke order of each pattern, which
only exists in code. This script clones every addon at the ref listed in pack.toml,
pulls `HexPattern.fromAngles(...)` registrations out of the listed registry files,
cross-checks them against the jar the pack ships, and writes
`src/hexdoc_maysmagic/_addons/<modid>/<modid>.patterns.hexdoc.json`.

The output is committed, so this only needs to be rerun when pack.toml changes.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import zipfile

from _pack import JARS, PACKAGE, SOURCES, load_pack

FROM_ANGLES = re.compile(r'fromAngles(?:Illegal)?\(\s*"([aqweds]*)"\s*,\s*HexDir\.(\w+)\s*\)')
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')
ID_FIRST = re.compile(r'^\s*(?:"[a-z0-9_]+"\s*,\s*)?"([a-z0-9_./]+)"\s*,\s*(?:HexPattern\.)?$')
COMMENT = re.compile(r"//[^\n]*|/\*.*?\*/", re.S)


def checkout(mod: dict):
    dest = SOURCES / mod["modid"]
    if not (dest / ".git").is_dir():
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "remote", "add", "origin", mod["source"]], check=True)
    git = ["git", "-C", str(dest)]
    ref = mod["ref"]
    # tags and branches can be fetched shallowly; bare commit hashes may need history
    if subprocess.run([*git, "fetch", "-q", "--depth", "1", "origin", ref]).returncode == 0:
        target = "FETCH_HEAD"
    else:
        subprocess.run([*git, "fetch", "-q", "origin"], check=True)
        target = ref
    subprocess.run([*git, "checkout", "-q", "--detach", target], check=True)
    return dest


def enclosing_call(text: str, pos: int) -> tuple[int, int]:
    """Return the span between the parentheses of the call containing `pos`."""
    depth, start = 0, pos
    while start > 0:
        start -= 1
        if text[start] == ")":
            depth += 1
        elif text[start] == "(":
            if depth == 0:
                break
            depth -= 1
    depth, end = 0, pos
    while end < len(text):
        if text[end] == "(":
            depth += 1
        elif text[end] == ")":
            if depth == 0:
                break
            depth -= 1
        end += 1
    return start + 1, end


def split_args(call: str) -> list[str]:
    args, depth, current, in_string = [], 0, "", False
    prev = ""
    for char in call:
        if char == '"' and prev != "\\":
            in_string = not in_string
        if not in_string:
            if char in "([{":
                depth += 1
            elif char in ")]}":
                depth -= 1
            elif char == "," and depth == 0:
                args.append(current.strip())
                current = ""
                prev = char
                continue
        current += char
        prev = char
    if current.strip():
        args.append(current.strip())
    return args


def extract(modid: str, text: str) -> list[dict]:
    text = COMMENT.sub("", text)
    patterns = []
    for match in FROM_ANGLES.finditer(text):
        start, end = enclosing_call(text, match.start())
        before, after = text[start : match.start()], text[match.end() : end]

        if first := ID_FIRST.match(before):
            name = first[1]
        else:
            literals = [s for s in STRING.findall(after) if s and s != modid]
            if not literals:
                continue  # not a registration (eg. a pattern used inside an action)
            name = literals[0]
        name = name.removeprefix(f"{modid}:")

        pattern = {
            "startdir": match[2],
            "signature": match[1],
            "id": f"{modid}:{name}",
        }
        if split_args(text[start:end])[-1] == "true":
            pattern["is_per_world"] = True
        patterns.append(pattern)
    return patterns


def verify(mod: dict, patterns: list[dict]) -> list[str]:
    """Compare what we read from source against the jar the pack actually ships."""
    problems = []
    modid = mod["modid"]
    with zipfile.ZipFile(JARS / mod["jar"]) as jar:
        classes = b"\0".join(
            jar.read(name) for name in jar.namelist() if name.endswith(".class")
        )
        lang = json.loads(jar.read(f"assets/{modid}/lang/en_us.json").decode("utf-8"))

    for pattern in patterns:
        name = pattern["id"].split(":", 1)[1]
        if pattern["signature"].encode() not in classes:
            problems.append(f"{pattern['id']}: signature {pattern['signature']} is not in the jar")
        if name.encode() not in classes:
            problems.append(f"{pattern['id']}: id is not in the jar")

    known = {p["id"] for p in patterns}
    for key in lang:
        if key.startswith(f"hexcasting.spell.{modid}:") and key.removeprefix("hexcasting.spell.") not in known:
            problems.append(f"{key}: named in the jar's lang file but not found in source")
    return problems


def main() -> int:
    failed = False
    for mod in load_pack()["mod"]:
        if "source" not in mod:
            continue
        modid = mod["modid"]
        source = checkout(mod)

        patterns: list[dict] = []
        for registry in mod["registries"]:
            patterns += extract(modid, (source / registry).read_text("utf-8"))

        problems = verify(mod, patterns)
        print(f"{modid}: {len(patterns)} patterns, {len(problems)} warnings")
        for problem in problems:
            print(f"  warning: {problem}")
        if not patterns:
            failed = True

        out = PACKAGE / "_addons" / modid
        out.mkdir(parents=True, exist_ok=True)
        (out / "__init__.py").touch()
        # hexdoc expects every plugin to describe where its book and assets live; the
        # addons are rendered as part of this book, so there is nothing to point at
        (out / f"{modid}.hexdoc.json").write_text(
            json.dumps({"book_url": None, "asset_url": mod["source"], "textures": {}}) + "\n",
            "utf-8",
        )
        (out / f"{modid}.patterns.hexdoc.json").write_text(
            json.dumps({"patterns": patterns}, indent=2) + "\n", "utf-8"
        )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
