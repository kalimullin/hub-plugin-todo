"""The star on an opened card of the core's records (Clean): the same size as the card's collapse chevron, 4 to its left, the card's text
stops short of both — the two buttons never stand on one another. The numbers are Clean's (modules/web/static/clean/clean.css, the
opened `.chat-head`: 24 wide, 6 from the edge); this reads the plugin's stylesheet as text."""
import os
import re
import unittest

with open(os.path.join(os.path.dirname(__file__), "..", "web", "style.css"), encoding="utf-8") as _f:
    CSS = _f.read()
OPENED = 'html.th-clean .row.chat-group:has(> .b > .chat-head[aria-expanded="true"])'
CHEVRON_RIGHT, CHEVRON_SIZE, GAP = 6, 24, 4


def rule(selector):
    found = re.findall(r"(?:^|[,\n])\s*" + re.escape(selector) + r"(?:\s*,[^{}]*)?\s*\{([^}]*)\}", CSS)
    assert found, selector
    return found[-1]   # the last one wins


def px(body, prop):
    m = re.search(r"(?:^|[\s;])" + prop + r":\s*(\d+)px", body)
    assert m, prop
    return int(m.group(1))


class OpenedCard(unittest.TestCase):
    def test_star_stands_left_of_the_chevron(self):
        star = rule(OPENED + " > .b > .td-msg-star")
        self.assertGreaterEqual(px(star, "right"), CHEVRON_RIGHT + CHEVRON_SIZE + GAP)
        self.assertEqual(px(star, "top"), 10)   # the chevron's top

    def test_star_is_as_big_as_the_chevron(self):
        self.assertEqual(px(rule("html.th-clean .row > .b > .td-msg-star"), "width"), CHEVRON_SIZE)

    def test_text_stops_short_of_both_buttons(self):
        star = rule(OPENED + " > .b > .td-msg-star")
        room = rule(OPENED + " > .b:has(> .td-msg-star)")
        self.assertGreaterEqual(px(room, "padding-right"), px(star, "right") + CHEVRON_SIZE + 6)


class ReplyToYou(unittest.TestCase):
    """A session's answer with its name line in a box: "Reply" and "Copy" stand in that line (`.meta`, as wide as the text), so the star
    is mounted there too, the next place out — not at the edge of the (much wider) block, where it stood far from them."""
    META = "html.th-clean .row > .b > .reply-box > .meta"

    def test_star_is_mounted_beside_reply_in_the_name_line(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "web", "main.js"), encoding="utf-8") as f:
            js = f.read()
        self.assertIn(':scope > .b > .reply-box > .meta > .reply-btn");\n      if (reply) reply.after(b);', js)

    def test_star_takes_the_place_after_copy(self):
        self.assertEqual(px(rule(self.META + " > .td-msg-star"), "right"), 56)   # Reply 0, Copy 28, the star 56
        self.assertNotIn("td-rx .row > .b > .reply-box", CSS)   # the core's "Reaction" is not in that line: no extra place, no gap

    def test_line_keeps_room_for_the_three_buttons(self):
        self.assertGreaterEqual(px(rule(self.META + ":has(> .td-msg-star)"), "padding-inline-end"), 84)


if __name__ == "__main__":
    unittest.main()
