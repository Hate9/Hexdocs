from importlib import import_module
from importlib.resources import Package

from hexdoc.plugin import (
    HookReturn,
    LoadTaggedUnionsImpl,
    ModPlugin,
    ModPluginImpl,
    ModPluginWithBook,
    hookimpl,
)
from jinja2.sandbox import SandboxedEnvironment
from typing_extensions import override

import hexdoc_maysmagic

from . import _compat, pages
from .__version__ import MINECRAFT_VERSION, PACK, PACK_VERSION, PY_VERSION

MODID = "maysmagic"

_compat.apply()


class MaysMagicPlugin(LoadTaggedUnionsImpl, ModPluginImpl):
    @staticmethod
    @hookimpl
    def hexdoc_load_tagged_unions() -> HookReturn[Package]:
        return [pages]

    @staticmethod
    @hookimpl
    def hexdoc_mod_plugin(branch: str) -> HookReturn[ModPlugin]:
        return [
            MaysMagicModPlugin(branch=branch),
            *(
                AddonModPlugin(branch=branch, mod=mod)
                for mod in PACK["mod"]
                if "source" in mod
            ),
        ]


class MaysMagicModPlugin(ModPluginWithBook):
    """The combined book: Hex Casting plus every addon in the pack."""

    @property
    @override
    def modid(self) -> str:
        return MODID

    @property
    @override
    def full_version(self) -> str:
        return f"{PACK_VERSION}.{PY_VERSION}"

    @property
    @override
    def mod_version(self) -> str:
        return PACK_VERSION

    @property
    @override
    def plugin_version(self) -> str:
        return PY_VERSION

    @property
    @override
    def compat_minecraft_version(self) -> str:
        return MINECRAFT_VERSION

    @override
    def resource_dirs(self) -> HookReturn[Package]:
        from ._export import generated

        return generated

    @override
    def jinja_template_root(self) -> tuple[Package, str]:
        return hexdoc_maysmagic, "_templates"

    @override
    def update_jinja_env(self, env: SandboxedEnvironment) -> None:
        # used by the welcome box and the per-entry addon badges
        env.globals["pack"] = PACK
        env.globals["pack_addons"] = {
            mod["modid"]: mod for mod in PACK["mod"] if "source" in mod
        }


class AddonModPlugin(ModPlugin):
    """Stands in for an addon that has no hexdoc plugin for the version in the pack.

    The addon's book, lang files and textures come straight from its jar (see
    `hexdoc.toml`); this only supplies the pattern data extracted from its source by
    `scripts/extract_patterns.py`, which is the one thing a jar can't tell us.
    """

    def __init__(self, branch: str, mod: dict[str, str]) -> None:
        super().__init__(branch=branch)
        self.mod = mod

    @property
    @override
    def modid(self) -> str:
        return self.mod["modid"]

    @property
    @override
    def full_version(self) -> str:
        return f"{self.mod['version']}.{PY_VERSION}"

    @property
    @override
    def mod_version(self) -> str:
        return self.mod["version"]

    @property
    @override
    def plugin_version(self) -> str:
        return PY_VERSION

    @property
    @override
    def compat_minecraft_version(self) -> str:
        return MINECRAFT_VERSION

    @override
    def resource_dirs(self) -> HookReturn[Package]:
        return import_module(f"{__package__}._addons.{self.modid}")
