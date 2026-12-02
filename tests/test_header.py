"""The page's header on a phone, as drawn in the "Module header" design.

One line: ☰, the mark and the name, and nothing else this page needs. The save
controls leave the header for a bar at the bottom of the screen that is only
there when it has something to say. On a desk the header looks as it did.
"""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "custom_components/gentle_cover/frontend/gentle-cover-page.js").read_text()


def phone_css() -> str:
    start = SOURCE.index("@media (max-width:600px) {")
    depth, i = 0, SOURCE.index("{", start)
    while True:
        depth += {"{": 1, "}": -1}.get(SOURCE[i], 0)
        if depth == 0:
            return SOURCE[start:i]
        i += 1


def method(name: str) -> str:
    start = SOURCE.index(f"  {name}(")
    return SOURCE[start:SOURCE.index("\n  }\n", start)]


class HeaderTest(unittest.TestCase):
    def test_the_menu_button_opens_home_assistants_menu(self):
        shell = method("renderShell")
        self.assertIn('class="bar-icon menu" data-menu aria-label="Open Home Assistant menu">${BAR_ICONS.menu}</button>', shell)
        self.assertIn('new Event("hass-toggle-menu", { bubbles: true, composed: true })', shell)

    def test_the_menu_icon_is_the_one_the_other_modules_draw(self):
        self.assertIn('menu: \'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                      'stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>\'',
                      SOURCE)

    def test_on_a_phone_the_header_is_one_line_of_52px_under_the_notch(self):
        css = phone_css()
        self.assertRegex(css, r"\.app-bar \{[^}]*flex-wrap:nowrap;")
        self.assertRegex(css, r"\.app-bar \{[^}]*min-height:calc\(52px \+ env\(safe-area-inset-top, 0px\)\)")
        self.assertRegex(css, r"\.bar-icon \{[^}]*width:44px; height:44px;")
        self.assertRegex(css, r"\.app-bar \.mark \{ margin-right:6px; \}")
        self.assertRegex(css, r"\.bar-title \{ font:700 18px/1\.2 var\(--font\); white-space:nowrap; overflow:hidden; "
                              r"text-overflow:ellipsis; min-width:0; \}")

    def test_header_stays_at_the_top(self):
        self.assertIn('<div class="chrome">', method("renderShell"))
        self.assertRegex(phone_css(), r"\.chrome \{[^}]*position:sticky; top:0;[^}]*background:var\(--canvas\)")


class SaveBarTest(unittest.TestCase):
    def test_the_save_controls_live_in_their_own_bar(self):
        shell = method("renderShell")
        bar = shell.index('<div class="save-bar idle" data-save-bar>')
        self.assertLess(bar, shell.index("data-save-state"))
        self.assertLess(bar, shell.index("data-save disabled"))

    def test_on_a_phone_it_sits_at_the_bottom_and_only_when_it_has_something_to_say(self):
        css = phone_css()
        self.assertRegex(css, r"\.save-bar \{[^}]*position:fixed; left:0; right:0; bottom:0;")
        self.assertRegex(css, r"\.save-bar \{[^}]*padding:10px 16px calc\(10px \+ env\(safe-area-inset-bottom, 0px\)\)")
        self.assertRegex(css, r"\.save-bar \{[^}]*background:var\(--surface\); border-top:1px solid var\(--line\)")
        self.assertRegex(css, r"\.save-bar\.idle \{ display:none; \}")
        self.assertRegex(css, r"\.save-bar button \{[^}]*height:44px")
        self.assertRegex(css, r"\.save-bar \.save-state \{[^}]*flex:1")

    def test_the_page_keeps_room_for_it_only_while_it_shows(self):
        # A class on the element, not :has(): WebKit did not re-match :has()
        # when the bar appeared in place.
        self.assertIn(":host(.save-room) .chrome ~ main { padding-bottom:calc(88px + env(safe-area-inset-bottom, 0px)); }",
                      phone_css())
        self.assertNotIn(":has(.save-bar", SOURCE)
        self.assertIn('this.classList.toggle("save-room", !idle);', SOURCE)

    def test_every_change_to_the_save_state_decides_whether_it_shows(self):
        # renderSaveState is the one path every edit, save and message takes.
        self.assertIn('classList.toggle("idle"', method("renderSaveState"))
        for caller in ("edited", "bindRoomForm", "async save", "async test", "renderBody"):
            with self.subTest(caller=caller):
                self.assertIn("this.renderSaveState()", method(caller))

    def test_a_message_goes_away_on_its_own(self):
        # Otherwise "Saved" would hold the bar over the page until the next edit.
        self.assertIn("setTimeout(() => this.renderSaveState()", method("renderSaveState"))


class PhoneFixesTest(unittest.TestCase):
    """Found while building the phone header, 2 Dec 2026."""

    def test_a_curtain_is_a_card_on_a_phone(self):
        # Five table columns ran wider than a phone; "On its own" was out of sight.
        for cell in ('class="tick normal" data-label="Normal"', 'class="tick gentle" data-label="Gentle"',
                     'class="own-cell" data-label="On its own"', 'class="remove"'):
            self.assertIn(cell, SOURCE)
        self.assertIn("table.curtains thead { display:none; }", SOURCE)
        self.assertIn("table.curtains td[data-label]::before { content:attr(data-label);", SOURCE)

    def test_a_disabled_button_does_not_light_up_on_hover(self):
        # A tap on an iPhone leaves :hover behind; Save with nothing to save stayed orange.
        self.assertIn("button.primary:hover:not(:disabled)", SOURCE)
        self.assertNotIn("button.primary:hover {", SOURCE)


class ReviewFixesTest(unittest.TestCase):
    def test_reloading_the_same_room_keeps_the_message(self):
        self.assertIn("if (!sameRoom) { this.status = \"\"; this.saveError = \"\"; }", SOURCE)

    def test_a_failed_apply_ends_with_its_outcome_in_the_bar(self):
        self.assertIn('this.status = "Not applied — try Test again";', SOURCE)

    def test_a_failed_save_is_said_in_the_bar(self):
        self.assertIn("`Not saved — ${this.saveError}`", SOURCE)

    def test_the_menu_button_does_not_grey_under_a_tap(self):
        self.assertIn(".bar-icon:hover:not(:disabled) { background:transparent; }", SOURCE)


if __name__ == "__main__":
    unittest.main()
