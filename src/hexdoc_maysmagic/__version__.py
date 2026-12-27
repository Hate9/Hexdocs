import tomllib
from importlib import resources

with resources.files(__package__).joinpath("pack.toml").open("rb") as _f:
    PACK = tomllib.load(_f)

# version of the modpack these docs describe
PACK_VERSION: str = PACK["pack"]["version"]
MINECRAFT_VERSION: str = PACK["pack"]["minecraft"]

# version of this docs package itself
PY_VERSION = "1.0.0"
