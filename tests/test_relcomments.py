"""The owner's comments on the release block's items: the route table with its default, the words that reach the session,
a repeated click that is the same comment, the comments kept under their item and forgotten with it.

Run: HUB_REPO=<core repo> python3 -m unittest discover -s tests
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import relcomments as rc  # noqa: E402

SESSIONS = {"launch-lead", "hub-dev", "other"}
ROW = {"item": "Тема Clean", "done": "в ядре", "block": "ответ Оли", "step": "влить PR", "to": "hub-dev", "comments": []}


class Route(unittest.TestCase):
    def test_the_table_names_a_session_for_an_item(self):
        self.assertEqual(rc.route("Тема Clean", {"Тема Clean": "hub-dev"}, SESSIONS), "hub-dev")

    def test_an_item_off_the_table_goes_to_the_default(self):
        self.assertEqual(rc.route("Мас-клиент", {"Тема Clean": "hub-dev"}, SESSIONS), "hub")
        self.assertEqual(rc.route("Мас-клиент", {"Тема Clean": "hub-dev"}, SESSIONS, "main-hub"), "main-hub")

    def test_the_star_entry_is_the_default_of_the_table(self):
        table = {"Тема Clean": "hub-dev", "*": "launch-lead"}
        self.assertEqual(rc.route("Мас-клиент", table, SESSIONS), "launch-lead")
        self.assertEqual(rc.route("Тема Clean", table, SESSIONS), "hub-dev")
        self.assertEqual(rc.route("Мас-клиент", {"*": "gone"}, SESSIONS, "main-hub"), "main-hub")

    def test_an_unknown_or_removed_session_falls_back_to_the_default(self):
        self.assertEqual(rc.route("Тема Clean", {"Тема Clean": "gone"}, SESSIONS), "hub")
        self.assertEqual(rc.route("Тема Clean", {"Тема Clean": "hub-dev"}, SESSIONS - {"hub-dev"}), "hub")

    def test_no_table_or_a_bad_one(self):
        for bad in (None, [], "x", {"Тема Clean": 5}, {"Тема Clean": None}):
            self.assertEqual(rc.route("Тема Clean", bad, SESSIONS), "hub")


class Message(unittest.TestCase):
    def test_the_words(self):
        self.assertEqual(rc.message(ROW, "Не успеваем"), "Комментарий владельца к пункту релиза «Тема Clean» "
                         "(готово: в ядре; мешает: ответ Оли; дальше: влить PR): Не успеваем")

    def test_an_empty_cell_is_left_out_and_no_cells_no_brackets(self):
        self.assertEqual(rc.message({**ROW, "block": ""}, "x"), "Комментарий владельца к пункту релиза «Тема Clean» "
                         "(готово: в ядре; дальше: влить PR): x")
        self.assertEqual(rc.message({"item": "А"}, "x"), "Комментарий владельца к пункту релиза «А»: x")

    def test_a_long_cell_is_cut_but_the_comment_is_whole(self):
        text = "слово " * 900
        out = rc.message({**ROW, "step": "шаг " * 200}, text.strip())
        self.assertTrue(out.endswith(": " + text.strip()))
        self.assertLess(out.index("): "), 700)


class Repeat(unittest.TestCase):
    def test_the_key_is_the_pages_send_id(self):
        self.assertEqual(rc.dedup_key("А", "x", "abc", 100), "rc:abc")
        self.assertEqual(rc.dedup_key("А", "x", " abc ", 100), "rc:abc")

    def test_without_an_id_the_same_words_in_a_minute_share_a_key(self):
        a = rc.dedup_key("А", "x", None, 600.1)
        self.assertEqual(a, rc.dedup_key("А", "x", "", 659.0))
        self.assertNotEqual(a, rc.dedup_key("А", "y", None, 600.1))
        self.assertNotEqual(a, rc.dedup_key("Б", "x", None, 600.1))
        self.assertLessEqual(len(a), 128)

    def test_the_same_words_a_moment_later_are_the_same_comment(self):
        state = rc.add({}, "А", {"id": "rc1", "text": "x", "at": 1000.0, "to": "hub-dev"})
        self.assertEqual(rc.recent(state, "А", "x", 1010.0)["id"], "rc1")
        self.assertIsNone(rc.recent(state, "А", "x", 1031.0))
        self.assertIsNone(rc.recent(state, "А", "y", 1010.0))
        self.assertIsNone(rc.recent(state, "Б", "x", 1010.0))


class Kept(unittest.TestCase):
    def test_comments_stay_in_order_under_their_item(self):
        state = {}
        for i in range(3):
            state = rc.add(state, "А", {"id": f"rc{i}", "text": f"t{i}", "at": 1000.0 + i, "to": "hub-dev"})
        self.assertEqual([c["id"] for c in state["А"]["c"]], ["rc0", "rc1", "rc2"])

    def test_add_does_not_change_the_given_state(self):
        state = rc.add({}, "А", {"id": "rc1", "text": "x", "at": 1.0, "to": "hub-dev"})
        rc.add(state, "А", {"id": "rc2", "text": "y", "at": 2.0, "to": "hub-dev"})
        self.assertEqual(len(state["А"]["c"]), 1)

    def test_a_hundred_comments_keep_the_last_fifty(self):
        state = {}
        for i in range(100):
            state = rc.add(state, "А", {"id": f"rc{i}", "text": "x", "at": float(i), "to": "hub-dev"})
        self.assertEqual((len(state["А"]["c"]), state["А"]["c"][0]["id"]), (rc.KEEP, "rc50"))

    def test_the_view_gives_each_row_its_route_and_comments(self):
        rel = {"title": "Релиз", "rows": [{"item": "Тема Clean", "done": "в ядре", "block": "", "step": "x"}, {"item": "Мас-клиент", "done": "", "block": "", "step": "x"}], "decisions": []}
        state = rc.add({}, "Тема Clean", {"id": "rc1", "text": "x", "at": 1.0, "to": "hub-dev"})
        out = rc.decorate(rel, state, {"Тема Clean": "hub-dev"}, SESSIONS, "main-hub")
        self.assertEqual([(r["to"], len(r["comments"])) for r in out["rows"]], [("hub-dev", 1), ("main-hub", 0)])
        self.assertNotIn("comments", rel["rows"][0])   # the track's own rows are not tgalleryed


class Gone(unittest.TestCase):
    def test_an_item_gone_from_the_track_is_marked_then_forgotten_after_the_term(self):
        state = rc.add(rc.add({}, "А", {"id": "1", "text": "x", "at": 1.0, "to": "t"}), "Б", {"id": "2", "text": "y", "at": 1.0, "to": "t"})
        state, changed = rc.prune(state, {"А", "Б"}, 100.0)
        self.assertFalse(changed)
        state, changed = rc.prune(state, {"А"}, 200.0)
        self.assertTrue(changed)
        self.assertEqual((set(state), state["Б"]["miss"]), ({"А", "Б"}, 200.0))   # still kept: a half-written track
        state, changed = rc.prune(state, {"А"}, 200.0 + rc.GONE_AFTER - 1)
        self.assertEqual((set(state), changed), ({"А", "Б"}, False))
        state, changed = rc.prune(state, {"А"}, 200.0 + rc.GONE_AFTER + 1)
        self.assertEqual((set(state), changed), ({"А"}, True))

    def test_an_item_that_came_back_is_not_forgotten(self):
        state = rc.add({}, "А", {"id": "1", "text": "x", "at": 1.0, "to": "t"})
        state, _ = rc.prune(state, set(), 100.0)
        state, changed = rc.prune(state, {"А"}, 150.0)
        self.assertTrue(changed)
        state, _ = rc.prune(state, {"А"}, 100.0 + 10 * rc.GONE_AFTER)
        self.assertEqual(len(state["А"]["c"]), 1)


if __name__ == "__main__":
    unittest.main()
