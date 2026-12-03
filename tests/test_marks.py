"""The owner's marks on "In progress" tasks: "done" / "not relevant" hide a task at once and, after the undo window,
tell whoever keeps it — once, however many clicks; a mark is keyed by the tracker keys and the title, not the track's
row; a mark whose task left the track is forgotten.

Run: HUB_REPO=<core repo> python3 -m unittest discover -s tests
"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
CORE = os.environ.get("HUB_REPO") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "agents-hub-core")
sys.path.insert(0, CORE)

import ongoing as o  # noqa: E402
from test_ongoing import NOW, ROWS_FREE, ROWS_OWNER, SESSIONS, track  # noqa: E402

PRES = ("17", "**Презентация для клиента**", "владелец", "Собрать слайды к пятнице", "01.11", "идёт у агента", "Слайды")


def tasks(rows_owner=ROWS_OWNER, rows_free=ROWS_FREE + [PRES]):
    return {t["src"]["n"]: t for t in o.view(o.parse_track(track(rows_owner, rows_free), NOW, SESSIONS), [], SESSIONS, NOW)["tasks"]}


class Keys(unittest.TestCase):
    def test_the_key_outlives_the_row_number_and_the_holder(self):
        a = tasks()["17"]
        moved = ("23",) + PRES[1:2] + ("search",) + PRES[3:]
        b = tasks(rows_free=[moved] + ROWS_FREE)["23"]
        self.assertEqual(a["key"], b["key"])
        self.assertNotEqual(a["id"], b["id"])

    def test_a_rewritten_title_with_the_same_jira_key_is_still_marked(self):
        a = tasks()["10"]   # "Окно пароля после оплаты (IT-423)"
        marks = {a["key"]: o.new_mark(a, "done", NOW)}
        rewritten = ("10", "**Окно пароля: после оплаты в Stripe** (IT-423)") + ROWS_FREE[0][2:]
        b = tasks(rows_free=[rewritten] + ROWS_FREE[1:])["10"]
        self.assertNotEqual(a["key"], b["key"])
        self.assertTrue(o.marked(marks, b))

    def test_every_task_has_its_own_key(self):
        got = tasks()
        self.assertEqual(len({t["key"] for t in got.values()}), len(got))


class Apply(unittest.TestCase):
    def setUp(self):
        self.t = tasks()["17"]
        self.k = self.t["key"]

    def test_a_double_click_is_one_mark_and_the_first_word_stays(self):
        m1 = o.apply_mark({}, "stale", self.k, self.t, NOW)
        m2 = o.apply_mark(m1, "stale", self.k, self.t, NOW + 0.2)
        m3 = o.apply_mark(m2, "done", self.k, self.t, NOW + 0.4)
        self.assertEqual(m1, m2)
        self.assertEqual(m3[self.k]["op"], "stale")
        self.assertEqual(m3[self.k]["at"], NOW)

    def test_undo_before_the_message_and_after(self):
        m = o.apply_mark({}, "done", self.k, self.t, NOW)
        self.assertEqual(o.apply_mark(m, "undo", self.k, None, NOW + 3), {})
        m[self.k]["sent"] = NOW + 9
        with self.assertRaises(o.Sent):
            o.apply_mark(m, "undo", self.k, None, NOW + 10)

    def test_a_task_that_is_gone_or_a_wrong_op(self):
        with self.assertRaises(LookupError):
            o.apply_mark({}, "done", "track:nope", None, NOW)
        with self.assertRaises(ValueError):
            o.apply_mark({}, "close", self.k, self.t, NOW)

    def test_due_after_the_hold_only_once(self):
        m = o.apply_mark({}, "done", self.k, self.t, NOW)
        self.assertEqual(o.due(m, NOW + o.HOLD - 1), [])
        self.assertEqual(o.due(m, NOW + o.HOLD), [self.k])
        m[self.k]["sent"] = NOW + o.HOLD
        self.assertEqual(o.due(m, NOW + 60), [])
        m[self.k].update(sent=None, retry=NOW + 300)
        self.assertEqual(o.due(m, NOW + 60), [])
        self.assertEqual(o.due(m, NOW + 300), [self.k])


class Hidden(unittest.TestCase):
    def test_a_marked_task_stays_hidden_until_the_track_drops_it(self):
        tr = o.parse_track(track(ROWS_OWNER, ROWS_FREE + [PRES]), NOW, SESSIONS)
        t = next(x for x in o.view(tr, [], SESSIONS, NOW)["tasks"] if x["src"]["n"] == "17")
        marks = o.apply_mark({}, "stale", t["key"], t, NOW)
        got = o.view(tr, [], SESSIONS, NOW, marks=marks)
        self.assertNotIn(t["key"], {x["key"] for x in got["tasks"]})
        self.assertEqual(got["total"], len(ROWS_OWNER) + len(ROWS_FREE))
        self.assertEqual(got["tracked"], len(ROWS_OWNER) + len(ROWS_FREE))
        self.assertEqual(o.gone(marks, tr, [], set()), [])            # still in the track: kept
        self.assertEqual(o.gone(marks, {"error": "трек не найден"}, [], set()), [])   # an error is not "gone"
        tr2 = o.parse_track(track(), NOW, SESSIONS)
        self.assertEqual(o.gone(marks, tr2, [], set()), [t["key"]])  # the keeper took it off: forget

    def test_a_board_task_covered_by_a_hidden_track_row_does_not_come_up(self):
        tr = o.parse_track(track(), NOW, SESSIONS)
        t = next(x for x in o.view(tr, [], SESSIONS, NOW)["tasks"] if x["src"]["n"] == "14")   # IT-832…
        board = {"slug": "search", "task": "TASK-4", "title": "Ещё одна задача (IT-832)", "desc": "", "updated": NOW}
        got = o.view(tr, [board], SESSIONS, NOW, marks=o.apply_mark({}, "done", t["key"], t, NOW))
        self.assertEqual([x for x in got["tasks"] if x["src"]["kind"] == "board"], [])

    def test_board_marks(self):
        board = {"slug": "launch", "task": "TASK-2", "title": "Скринкаст", "desc": "", "updated": NOW}
        got = o.view({"tasks": []}, [board], SESSIONS, NOW)
        t = got["tasks"][0]
        self.assertEqual(t["key"], "board:launch:TASK-2")
        marks = o.apply_mark({}, "done", t["key"], t, NOW, lead="launch")
        self.assertEqual(o.view({"tasks": []}, [board], SESSIONS, NOW, marks=marks)["tasks"], [])
        self.assertEqual(o.gone(marks, {"tasks": []}, [board], {"launch"}), [])
        self.assertEqual(o.gone(marks, {"tasks": []}, [], set()), [])            # the board did not read: kept
        self.assertEqual(o.gone(marks, {"tasks": []}, [], {"launch"}), [t["key"]])   # off In Progress: forget


class Message(unittest.TestCase):
    def test_a_track_task_goes_to_the_keeper_with_its_row(self):
        t = tasks()["17"]
        to, text = o.message(o.new_mark(t, "stale", NOW), "/x/open-tasks.md", "plan")
        self.assertEqual(to, "plan")
        for part in ("«Неактуально»", "строка 17", "«Движутся без владельца»", "«Презентация для клиента»", "/x/open-tasks.md", "убери"):
            self.assertIn(part, text)
        to, text = o.message(o.new_mark(t, "done", NOW))
        self.assertEqual(to, o.TRACK_KEEPER)
        self.assertIn("«Готово»", text)
        self.assertIn("закрой", text)

    def test_a_board_task_goes_to_the_lead_or_the_hub(self):
        board = {"slug": "launch", "task": "TASK-2", "title": "Скринкаст", "desc": "", "updated": NOW}
        t = o.view({"tasks": []}, [board], SESSIONS, NOW)["tasks"][0]
        to, text = o.message(o.new_mark(t, "done", NOW, lead="launch-lead"))
        self.assertEqual(to, "launch-lead")
        self.assertIn("доски направления launch, TASK-2", text)
        self.assertEqual(o.message(o.new_mark(t, "done", NOW))[0], "hub")

    def test_a_200_letter_title(self):
        long = "Очень длинное название задачи " * 7
        row = ("31", f"**{long[:200]}**", "launch", "Шаг", "01.11", "идёт у агента", "")
        t = tasks(rows_free=[row])["31"]
        to, text = o.message(o.new_mark(t, "done", NOW))
        self.assertIn(t["title"], text)
        self.assertLessEqual(len(t["title"]), 121)


class Chat(unittest.TestCase):
    """"Continue in chat": the session that leads the task; a closed one — its direction; none — the keeper."""
    S = {"gallery": {"state": "parked", "backlog": "gallery"}, "gallery-pay-audit": {"state": "retired", "role": "executor", "raised_by": "gallery"},
         "launch": {"state": "asleep"}, "old": {"state": "retired", "role": "worker"}, "lead": {"state": "idle", "backlog": "launch"}}

    def task(self, **kw):
        return {"session": "", "holder": "", "holder_kind": "owner", "about": "", "step": "", "product": "", "src": {"kind": "track"}, **kw}

    def test_order(self):
        c = lambda t, d={}: o.chat_for(t, self.S, d, "plan")   # noqa: E731
        self.assertEqual(c(self.task(session="launch")), "launch")
        # the screenshot's case: no session in "У кого", the task dN in the step went to gallery
        self.assertEqual(c(self.task(step="Аудит сделан, сессия gallery-pay d164139 закрыта"), {"d164139": "gallery-pay-audit"}), "gallery")
        self.assertEqual(c(self.task(step="Готовит сессия launch")), "launch")
        self.assertEqual(c(self.task(product="Gallery")), "gallery")
        self.assertEqual(c(self.task(session="old")), "plan")
        self.assertEqual(c(self.task()), "plan")
        board = self.task(holder="launch", holder_kind="direction", src={"kind": "board", "slug": "launch", "task": "TASK-1"})
        self.assertEqual(c(board), "lead")


class Sender(unittest.TestCase):
    """The module's route and its sender pass, with the core's state and the inbox replaced: a burst of clicks gives one
    message after the hold; an undo inside the hold gives none."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        env = {"HUB_STATE_DIR": cls.dir, "HUB_MODULE": "todo"}
        old = {k: os.environ.get(k) for k in env}
        os.environ.update(env)   # main reads the journal folder at import, the module data folder by its name
        try:
            import main
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        cls.main = main

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def setUp(self):
        m = self.main
        store, sent = {}, []

        class State:
            def get(self, k, default=None):
                import copy
                return copy.deepcopy(store.get(k, default))

            def set(self, k, v):
                store[k] = v
        tr = o.parse_track(track(ROWS_OWNER, ROWS_FREE + [PRES]), NOW, SESSIONS)

        class FakeTrack:
            path = "/x/open-tasks.md"
            got = tr

            def get(self, now, sessions=()):
                return self.got

        class FakeBoards:
            dirs = {}

            def get(self):
                return []

        st = {"sessions": {s: {"state": "idle"} for s in SESSIONS}}
        patches = {"state": State(), "settings": lambda: {"track_keeper": "planner"}}
        self.old = {k: getattr(m.hubmod, k) for k in ("state", "settings", "fact")}
        self.old_live, self.old_track, self.old_boards = m.LIVE.view, m.TRACK, m.BOARDS
        for k, v in patches.items():
            setattr(m.hubmod, k, v)
        m.hubmod.fact = lambda type, data=None, entity=None, dedup_key=None, wait=None: (
            sent.append((type, data, dedup_key)) or (len(sent), None))
        m.LIVE.view = lambda fn: fn(st, None)
        m.TRACK, m.BOARDS = FakeTrack(), FakeBoards()
        self.store, self.sent, self.track = store, sent, m.TRACK
        self.key = next(t["key"] for t in o.view(tr, [], SESSIONS, NOW)["tasks"] if t["src"]["n"] == "17")

    def tearDown(self):
        m = self.main
        for k, v in self.old.items():
            setattr(m.hubmod, k, v)
        m.LIVE.view, m.TRACK, m.BOARDS = self.old_live, self.old_track, self.old_boards

    def click(self, op, key=None):
        class Req:
            owner = True

            def json(_):
                return {"key": key or self.key, "op": op}
        return self.main.ogmark(Req())

    def test_three_quick_clicks_one_message_after_the_hold(self):
        import time
        for op in ("stale", "stale", "done"):
            self.click(op)
        at = self.store["og"][self.key]["at"]
        self.main.og_tick(at + 2)
        self.assertEqual(self.sent, [])
        self.main.og_tick(at + o.HOLD)
        self.main.og_tick(at + o.HOLD + 1)
        self.main.og_tick(time.time() + 60)
        self.assertEqual(len(self.sent), 1)
        typ, data, dedup = self.sent[0]
        self.assertEqual((typ, data["to"]), ("message.received", "planner"))
        self.assertIn("«Неактуально»", data["text"])
        self.assertTrue(dedup.startswith("og:"))
        self.assertTrue(self.store["og"][self.key]["sent"])
        with self.assertRaises(self.main.hubmod.HTTPError):   # sent: no undo any more
            self.click("undo")

    def test_undo_inside_the_hold_sends_nothing(self):
        self.click("done")
        at = self.store["og"][self.key]["at"]
        self.click("undo")
        self.main.og_tick(at + o.HOLD + 1)
        self.assertEqual(self.sent, [])
        self.assertEqual(self.store["og"], {})

    def test_a_mark_whose_row_left_the_track_is_forgotten_unsent_or_sent(self):
        self.click("done")
        at = self.store["og"][self.key]["at"]
        self.track.got = o.parse_track(track(), NOW, SESSIONS)   # the keeper took row 17 off before the hold was over
        self.main.og_tick(at + 1)
        self.assertEqual(self.store["og"], {})
        self.main.og_tick(at + o.HOLD + 1)
        self.assertEqual(self.sent, [])

    def test_a_task_not_in_progress_is_404_and_not_the_owner_is_403(self):
        with self.assertRaises(self.main.hubmod.HTTPError) as e:
            self.click("done", key="track:nope")
        self.assertEqual(e.exception.status, 404)

        class Req:
            owner = False

            def json(_):
                return {"key": self.key, "op": "done"}
        with self.assertRaises(self.main.hubmod.HTTPError) as e:
            self.main.ogmark(Req())
        self.assertEqual(e.exception.status, 403)


if __name__ == "__main__":
    unittest.main()
