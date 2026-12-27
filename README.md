# May's Magic Hex Book

One web book for Hex Casting and every Hex addon in
[May's Magic Modpack](https://modrinth.com/modpack/mays-magic-modpack) 3.6 (Minecraft 1.19.2, Quilt).
It is the same notebook you read in-game with the pack installed, built with
[hexdoc](https://hexdoc.hexxy.media) from the exact mod files the pack ships.

| Mod | Version in the pack | Source | License |
| --- | --- | --- | --- |
| Hex Casting | 0.10.3 | [FallingColors/HexMod](https://github.com/FallingColors/HexMod) | MIT |
| Hexal | 0.2.18 | [FallingColors/Hexal](https://github.com/FallingColors/Hexal) | MIT |
| MoreIotas | 0.0.3 | [Talia-12/MoreIotas](https://github.com/Talia-12/MoreIotas) | MIT |
| Hex Gloop | 0.1.1 | [SamsTheNerd/HexGloop](https://github.com/SamsTheNerd/HexGloop) | LGPL-3.0 |
| HexKinetics | 0.7.2 | [Sonunte/HexKinetics](https://github.com/Sonunte/HexKinetics) | MIT |
| Hexlink | 2.2.4 | [Jempasam/Hexlink](https://github.com/Jempasam/Hexlink) | MIT |
| HexTweaks | 3.2.3 | [walksanatora/HexTweaks](https://github.com/walksanatora/HexTweaks) | WTFPL |
| Mediaworks | 1.0.4 | [artynova/mediaworks](https://github.com/artynova/mediaworks) | MIT |
| Hexbound | 0.1.2 | [object-Object/hexbound](https://github.com/object-Object/hexbound) (fork; the original repository is gone) | MIT |

## How it works

- `src/hexdoc_maysmagic/pack.toml` pins each mod to the jar the pack downloads (URL and sha512)
  and to the source revision that jar was built from.
- `scripts/import_jars.py` downloads the jars and unpacks their `assets/` and `data/` into `mods/`.
  hexdoc reads the addon books, lang files, recipes, models and textures from there. Those files are
  committed because the site links textures to this repository.
- `scripts/extract_patterns.py` reads pattern stroke orders out of each addon's source (the one thing
  a jar can't provide), cross-checks them against the jar, and writes them to
  `src/hexdoc_maysmagic/_addons/`.
- Hex Casting itself comes from the `hexdoc-hexcasting==0.10.3.1.0` package.
- `hexdoc.toml` merges all of it into one book. `[flags]` mirrors which optional entries the pack's
  mod list enables in-game.
- `src/hexdoc_maysmagic/_compat.py` relaxes a few hexdoc checks that the 1.19.2 addon books fail
  but Patchouli accepts, so nothing in `mods/` needs hand editing.

## Building

Needs [uv](https://docs.astral.sh/uv/) and, on Linux, `xvfb` (hexdoc renders block models with OpenGL).

```sh
uv sync
export GITHUB_REPOSITORY=hate9/hexdocs GITHUB_SHA=$(git rev-parse HEAD) \
       GITHUB_PAGES_URL=https://hate9.github.io/hexdocs HEXDOC_BRANCH=main
xvfb-run -a uv run hexdoc build
uv run hexdoc merge   # the site is now in _site/dst/docs
```

Textures are linked from `raw.githubusercontent.com` at `GITHUB_SHA`, so they only show up once that
commit is pushed.

`.github/workflows/docs.yml` does the same on every push to `main` and deploys to GitHub Pages
(set Settings → Pages → Source to "GitHub Actions" once).

## Updating for a new pack version

1. Edit `src/hexdoc_maysmagic/pack.toml`: new jar URLs and hashes from the pack's
   `modrinth.index.json`, and the matching source `ref` for each addon.
2. `python scripts/import_jars.py`
3. `python scripts/extract_patterns.py` and read its warnings: a pattern "not in the jar" means the
   `ref` doesn't match the jar.
4. Rebuild. Fix anything new with `[flags]`, `[link_overrides]` or `[textures]` in `hexdoc.toml`.
