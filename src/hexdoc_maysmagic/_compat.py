"""Small patches that make hexdoc as lenient as Patchouli is in-game.

The addon books in this pack were written for Patchouli 1.19.2 and never had to pass
hexdoc's stricter validation, so a few of them rely on things Patchouli tolerates.
Fixing that here keeps the unpacked jar contents in `mods/` byte-for-byte original.
"""

import logging

from hexdoc.patchouli import Category, Entry
from hexdoc.patchouli.text import BookLink, LinkStyle
from jinja2 import pass_context
from hexdoc.patchouli.page import Page


logger = logging.getLogger(__name__)

_strict_href = LinkStyle.href


@pass_context
def _lenient_href(self: LinkStyle, context):
    """A dead link in-game does nothing when clicked; don't fail the whole build."""
    if isinstance(self.value, BookLink) and self.value.book_links_key not in context["book_links"]:
        logger.warning(f"Broken link (add it to link_overrides in hexdoc.toml): {self.value}")
        return "#"
    return _strict_href.__wrapped__(self, context) if hasattr(_strict_href, "__wrapped__") else _strict_href(self, context)


def _subclasses(cls: type) -> list[type]:
    found = [cls]
    for subclass in cls.__subclasses__():
        found += _subclasses(subclass)
    return found


def apply() -> None:
    # Patchouli reads sortnum as a number; addons use eg. 5.5 to slot between entries
    for model in (Entry, Category):
        model.model_fields["sortnum"].annotation = float
        model.model_rebuild(force=True)

    # Patchouli ignores keys a page type doesn't use (eg. a leftover "input" on a
    # text page); hexdoc rejects them
    import hexdoc_hexcasting.book.page.pages  # noqa: F401  (registers Hex's page types)

    from . import pages  # noqa: F401

    for model in _subclasses(Page):
        model.model_config["extra"] = "ignore"
        model.model_rebuild(force=True)

    # hexdoc-hexcasting insists that a pattern page's anchor equals its pattern id.
    # That's a style rule for Hex's own book; in-game nothing depends on it
    from hexdoc_hexcasting.book.page.pages import LookupPatternPage

    del LookupPatternPage.__pydantic_decorators__.model_validators["_check_anchor"]
    LookupPatternPage.model_rebuild(force=True)

    LinkStyle.href = _lenient_href  # type: ignore
