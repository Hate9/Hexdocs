"""Page types that addons in the pack define and hexdoc-hexcasting doesn't know."""

from hexdoc.patchouli.page import EmptyPage


class EverbookEntryPage(EmptyPage, type="hexal:everbook_entry"):
    """In-game, shows a pattern saved in the reader's own Everbook. Nothing to show here."""
