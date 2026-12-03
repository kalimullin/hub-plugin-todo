"""Tests of the item builder: synthetic cases and a replay of a copy of a hub journal.

Run: HUB_REPO=<core repo> python3 -m unittest discover -s tests
The replay needs a journal copy: TODO_REPLAY=<folder with journal.jsonl> (skipped without it).
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
CORE = os.environ.get("HUB_REPO") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "agents-hub-core")
sys.path.insert(0, CORE)

import todo_items as t  # noqa: E402

NOW = 1_800_000_000.0


def sess(name, **kw):
    return {"name": name, "state": "idle", **kw}


def ask(rid, question="Which one?", options=("A", "B"), since=NOW - 60, **kw):
    return {"request_id": rid, "tool": "AskUserQuestion", "since": since,
            "input": {"questions": [{"question": question, "options": [{"label": o} for o in options]}]}, **kw}


def state(*sessions, **kw):
    return {"seq": 100, "sessions": {s["name"]: s for s in sessions}, "owner": {"seen": {}}, "delegations": {}, **kw}


def json_round(x):
    return json.loads(json.dumps(x))


def ids(view, key="now"):
    return [x["id"] for x in view[key]]


class Classify(unittest.TestCase):
    def test_question_or_task(self):
        for text in ("Как rewarded-реклама повлияла на конверсию?", "почему упал тест", "Сравни A и B",
                     "what is up for release", "Посмотри упоминания и скажи, что важно", "есть ли у нас ключ?"):
            self.assertTrue(t.is_question(text), text)
        for text in ("сделай кнопку синей", "запусти тесты?", "ок", "Fix the bug", "Да, делай", "/compact", ""):
            self.assertFalse(t.is_question(text), text)


class Index(unittest.TestCase):
    def ev(self, seq, type, entity=None, **data):
        return {"seq": seq, "ts": NOW + seq, "type": type, "entity": entity, "data": data}

    def test_reply_to_owner_message(self):
        ix = t.Index()
        for e in (self.ev(1, "message.received", to="a", text="Как дела с отчётом?", owner=True, channel="web"),
                  self.ev(2, "turn.started", "a", marker="m1"),
                  self.ev(3, "owner.file", path="/x/chart.png", caption="chart", sender="a", channel="session"),
                  self.ev(4, "turn.result", "a", text="Отчёт готов: конверсия −7%\n\nПодробности…")):
            ix.feed(e)
        a = ix.answers["m1"]
        self.assertEqual((a["who"], a["seq"], a["question"]), ("a", 4, True))
        self.assertEqual(a["title"], "Отчёт готов: конверсия −7%")
        self.assertEqual([f["path"] for f in a["files"]], ["/x/chart.png"])

    def test_inserted_message_joins_the_running_turn(self):
        ix = t.Index()
        for e in (self.ev(1, "turn.started", "a", marker="m0"),
                  self.ev(2, "message.received", to="a", text="почему так долго?", owner=True, channel="web"),
                  self.ev(3, "message.inject", "m2", channel="web", owner=True),
                  self.ev(4, "turn.result", "a", text="Ждал тесты")):
            ix.feed(e)
        self.assertEqual(list(ix.answers), ["m2"])

    def test_quiet_stopped_and_foreign_turns_give_no_answer(self):
        ix = t.Index()
        for e in (self.ev(1, "message.received", to="a", text="как дела?", owner=True, channel="web"),
                  self.ev(2, "turn.started", "a", marker="m1"), self.ev(3, "turn.result", "a", text="—"),
                  self.ev(4, "message.received", to="a", text="а сейчас?", owner=True, channel="web"),
                  self.ev(5, "turn.started", "a", marker="m4"),
                  self.ev(6, "turn.result", "a", text="API Error: Can't reach the API server", is_error=True),
                  self.ev(7, "message.received", to="a", text="как дела?", sender="b", channel="session"),
                  self.ev(8, "turn.started", "a", marker="m7"), self.ev(9, "turn.result", "a", text="ответ b"),
                  self.ev(10, "message.received", to="a", text="нажми", owner=True, channel="web", action=True),
                  self.ev(11, "turn.started", "a", marker="m10"), self.ev(12, "turn.result", "a", text="нажал")):
            ix.feed(e)
        self.assertEqual(ix.answers, {})

    def test_a_repeat_of_an_event_is_not_folded_twice(self):
        ix = t.Index()
        e = self.ev(1, "message.received", to="a", text="как?", owner=True, channel="web")
        self.assertTrue(ix.feed(e))
        self.assertFalse(ix.feed(e))

    def test_saved_index_keeps_answers(self):
        ix = t.Index()
        for e in (self.ev(1, "message.received", to="a", text="как?", owner=True, channel="web"),
                  self.ev(2, "turn.started", "a", marker="m1"), self.ev(3, "turn.result", "a", text="так")):
            ix.feed(e)
        again = t.Index(json.loads(json.dumps(ix.saved())))
        self.assertEqual(again.answers, ix.answers)
        self.assertEqual(again.seq, 3)


class Build(unittest.TestCase):
    def test_kinds_from_the_state(self):
        st = state(sess("a", pending=[ask("r1"), {"request_id": "p1", "tool": "Bash", "since": NOW - 5,
                                                  "input": {"command": "docker compose up -d"}},
                                      {"request_id": "p2", "tool": "Bash", "since": NOW - 4, "input": {}}]),
                   sess("b", requests=[{"tool": "teams", "state": "needs-owner", "since": NOW - 9, "why": "chat"},
                                       {"tool": "jira", "state": "granted", "since": NOW - 9}],
                        waiting={"text": "ответа владельца про баннер", "ts": NOW - 30}),
                   sess("c", waiting={"text": "old", "ts": NOW - 99, "stale": True}),
                   sess("gone", state="removed", pending=[ask("r9")]),
                   mcp_waits={"atlassian": {"": {"since": NOW - 7}}},
                   feeds={"todo": [{"id": "p55", "by": "c", "ts": NOW - 3, "text": "Введите токен\nв терминале"}]})
        st["sessions"]["c"]["mcp_waits"] = {"atlassian": ""}
        v = t.build(st, t.Index(), NOW)
        kinds = {x["id"]: x["kind"] for x in v["now"]}
        # the first open permission only (one decision at a time); a stale waiting and a removed session give nothing
        self.assertEqual(kinds, {"q:a:r1": "asked", "q:a:p1": "perm", "t:b:teams": "tool", "w:b:" + str(NOW - 30): "wait",
                                 "m:atlassian:": "mcp", "a:p55": "action"})
        self.assertEqual(ids(v)[:3], ["q:a:p1", "t:b:teams", "m:atlassian:"])   # blockers first
        perm = next(x for x in v["now"] if x["kind"] == "perm")
        self.assertEqual(perm["title"], "docker compose up -d")
        asked = next(x for x in v["now"] if x["kind"] == "asked")
        self.assertEqual(asked["options"], ["A", "B"])
        action = next(x for x in v["now"] if x["kind"] == "action")
        self.assertEqual((action["title"], action["note"], action["who"]), ("Введите токен", "в терминале", "c"))

    def test_hub_card_in_asks_and_pending_is_one_item(self):
        a = ask("r1")
        st = state(sess("a", pending=[a], asks=[{**a, "id": "q7", "since": NOW - 60}]))
        self.assertEqual(ids(t.build(st, t.Index(), NOW)), ["q:a:r1"])

    def test_stale_hub_card_leaves(self):
        st = state(sess("a", asks=[{**ask("r1"), "id": "q7", "since": NOW - 2 * t.DAY}]))
        self.assertEqual(ids(t.build(st, t.Index(), NOW)), [])

    def test_several_questions_or_previews_have_no_quick_options(self):
        two = ask("r1")
        two["input"]["questions"].append({"question": "And?", "options": [{"label": "X"}]})
        prev = ask("r2")
        prev["input"]["questions"][0]["options"][0]["preview"] = "/x/a.png"
        v = t.build(state(sess("a", pending=[two, prev])), t.Index(), NOW)
        self.assertEqual([x["options"] for x in v["now"]], [[], []])
        self.assertEqual(v["now"][0]["many"] + v["now"][1]["many"], 3)

    def test_done_undone_later_and_back_in_time(self):
        st = state(sess("a", pending=[ask("r1")]), feeds={"todo": [{"id": "p1", "by": "a", "ts": NOW - 3, "text": "Токен"}]})
        ix = t.Index()
        marks = t.apply_mark({}, "done", "a:p1", NOW, title="Токен", who="a")
        v = t.build(st, ix, NOW, own={"marks": marks, "q": {}})
        self.assertEqual((ids(v), ids(v, "done")), (["q:a:r1"], ["a:p1"]))
        marks = t.apply_mark(marks, "undone", "a:p1", NOW)
        self.assertEqual(ids(t.build(st, ix, NOW, own={"marks": marks, "q": {}})), ["q:a:r1", "a:p1"])
        marks = t.apply_mark(marks, "later", "q:a:r1", NOW, until=NOW + 3600)   # a card can be deferred
        v = t.build(st, ix, NOW + 3599, own={"marks": marks, "q": {}})
        self.assertEqual((ids(v), ids(v, "later")), (["a:p1"], ["q:a:r1"]))
        v = t.build(st, ix, NOW + 3600, own={"marks": marks, "q": {}})   # deferred comes back on time
        self.assertEqual((ids(v), ids(v, "later")), (["q:a:r1", "a:p1"], []))
        with self.assertRaises(ValueError):
            t.apply_mark({}, "later", "x", NOW, until=NOW - 1)
        with self.assertRaises(ValueError):
            t.apply_mark({}, "drop", "x", NOW)

    def test_done_item_whose_post_is_gone_stays_in_done_for_a_day(self):
        marks = t.apply_mark({}, "done", "a:p1", NOW, title="Токен", who="a")
        v = t.build(state(sess("a")), t.Index(), NOW + 60, own={"marks": marks, "q": {}})
        self.assertEqual([(x["id"], x["title"], x.get("gone")) for x in v["done"]], [("a:p1", "Токен", True)])
        self.assertEqual(t.build(state(sess("a")), t.Index(), NOW + t.DAY, own={"marks": marks, "q": {}})["done"], [])

    def test_a_done_mark_never_hides_what_a_session_still_waits_for(self):
        # review №2 and the owner's 09.11 word: every item has a tick; on a card, a permission or "waits for your word"
        # the page first answers the session ("Не нужно", a deny), then records the mark. A mark on an item that is
        # still open hides nothing (the answer did not reach the session); once it is gone, it is in "Done", without "Undo"
        st = state(sess("a", pending=[ask("r1"), {"request_id": "p1", "tool": "Bash", "since": NOW - 5, "input": {}}]),
                   sess("b", waiting={"text": "ответа владельца", "ts": NOW - 30}))
        old = {k: {"d": NOW - 60, "t": "x", "w": "a"} for k in ("q:a:r1", "q:a:p1", f"w:b:{NOW - 30}", "q:a:gone")}
        v = t.build(st, t.Index(), NOW, own={"marks": old, "q": {}})
        self.assertEqual(sorted(ids(v)), sorted(["q:a:r1", "q:a:p1", f"w:b:{NOW - 30}"]))
        self.assertEqual([(x["id"], x["kind"], x["back"]) for x in v["done"]], [("q:a:gone", "asked", False)])
        self.assertEqual({x["back"] for x in v["now"]}, {False})
        self.assertEqual(t.apply_mark({}, "done", "q:a:r1", NOW)["q:a:r1"]["d"], NOW)
        self.assertTrue(t.tickable("a:p1") and t.tickable("r:m4") and not t.tickable("w:b:1"))
        # a card of several questions carries all of them: "Не нужно" answers each
        many = state(sess("a", pending=[{"request_id": "r2", "tool": "AskUserQuestion", "since": NOW - 5,
                                         "input": {"questions": [{"question": "Q1?", "options": []}, {"question": "Q2?", "options": []}]}}]))
        self.assertEqual(t.build(many, t.Index(), NOW)["now"][0]["qs"], ["Q1?", "Q2?"])

    def test_waits_for_your_word_says_what_is_needed(self):
        # owner 09.11: "Задача владельца task-1..3 (ABC-12/14/20)" says nothing. The board's task numbers become their
        # titles, and the ask from the session's last reply is the title
        board = {1: "Тёмная тема (ABC-12)", 2: "Организмы (ABC-14)", 3: "Pricing и Account (ABC-20)"}
        ix = t.Index()
        ix.feed({"seq": 5, "ts": NOW - 10, "type": "turn.result", "entity": "ds",
                 "data": {"text": "Бэклог прочитан.\n\nЖду, с какой задачи начнём. Предлагаю ABC-20.\n\n"
                                  "В списке сессий стоит пометка, что я жду."}})
        st = state(sess("ds", backlog="ds", waiting={"text": "задачи владельца — task-1..3 (ABC-12/14/20)", "ts": NOW - 30}),
                   sess("li", waiting={"text": "задач владельца — task-7", "ts": NOW - 30}))
        v = t.build(st, ix, NOW, tasks=lambda slug: board if slug == "ds" else {})
        got = {x["who"]: x for x in v["now"]}
        self.assertEqual(got["ds"]["title"], "Жду, с какой задачи начнём. Предлагаю Pricing и Account (ABC-20).")
        self.assertEqual(got["ds"]["note"], "Задачи владельца — Тёмная тема (ABC-12), Организмы (ABC-14), Pricing и Account (ABC-20)")
        self.assertEqual((got["li"]["title"], got["li"]["note"]), ("Задач владельца — task-7", ""))   # no board, no reply
        # the last reply survives a module restart; a save of an older module (no "said") is caught up from the journal
        self.assertEqual(t.Index(json_round(ix.saved())).said["ds"]["ts"], NOW - 10)
        old = t.Index({"seq": 99, "answers": []})
        self.assertFalse(old.feed({"seq": 5, "ts": NOW - 10, "type": "turn.result", "entity": "ds", "data": {"text": "Жду ответа."}}))
        self.assertEqual(old.said["ds"]["text"], "Жду ответа.")

    def test_long_question_keeps_its_end(self):
        # review №5: the question itself ("…Делаю?") is at the end of a long card text
        long = "Нашёл ещё около 18 ГБ в кэшах и старых сборках, " * 12 + "Удаляю их?"
        v = t.build(state(sess("a", pending=[ask("r1", question=long)])), t.Index(), NOW)
        title = v["now"][0]["title"]
        self.assertLessEqual(len(title), 300)
        self.assertTrue(title.startswith("…") and title.endswith("Удаляю их?"), title)

    def test_prune_keeps_the_state_small(self):
        marks = {"old": {"d": NOW - t.DONE_KEEP - 1}, "new": {"d": NOW - 5}, "later-gone": {"l": NOW - 5},
                 "later-live": {"l": NOW - 5}, "later-future": {"l": NOW + 99}}
        self.assertEqual(set(t.prune(marks, {"later-live"}, NOW)), {"new", "later-live", "later-future"})

    def answers(self):
        ix = t.Index()
        seq = 0
        for to, text, reply in (("a", "Как конверсия?", "Упала на 7%"), ("a", "сделай отчёт", "Отчёт готов"),
                                ("b", "почему тест красный?", "Сеть")):
            seq += 1
            ix.feed({"seq": seq, "ts": NOW - 100 + seq, "type": "message.received", "entity": None,
                     "data": {"to": to, "text": text, "owner": True, "channel": "web"}})
            mid = f"m{seq}"
            seq += 1
            ix.feed({"seq": seq, "ts": NOW - 100 + seq, "type": "turn.started", "entity": to, "data": {"marker": mid}})
            seq += 1
            ix.feed({"seq": seq, "ts": NOW - 100 + seq, "type": "turn.result", "entity": to, "data": {"text": reply}})
        return ix

    def test_questions_and_reviews(self):
        ix = self.answers()
        st = state(sess("a"), sess("b"))
        st["owner"]["seen"] = {"b": 9}
        v = t.build(st, ix, NOW)
        self.assertEqual([(q["id"], q["unread"]) for q in v["questions"]], [("m7", False), ("m1", True)])
        self.assertEqual([(r["id"], r["kind"]) for r in v["review"]], [("r:m4", "review")])
        st["owner"]["seen"] = {"a": 6}   # the owner opened the session: the result is read, nothing to look at
        self.assertEqual(t.build(st, ix, NOW)["review"], [])
        q = t.qmark({"m1": {"s": 1}}, "archive", "m7", ix)   # a star of the older module (its own mark) is dropped
        self.assertEqual(q, {"m7": {"a": 1}})
        v = t.build(st, ix, NOW, own={"marks": {}, "q": {"m1": {"s": 1}, **q}})
        self.assertEqual([(x["id"], x["star"], x["archived"]) for x in v["questions"]],
                         [("m7", False, True), ("m1", False, False)])
        with self.assertRaises(ValueError):   # the star is the ⭐ reaction now, not a module mark
            t.qmark(q, "star", "m1", ix)
        self.assertIsNone(t.question(ix, "m4"))   # a task result is not a question
        self.assertEqual(t.question(ix, "m1")["body"], "Упала на 7%")

    def test_star_is_the_reaction_on_the_answer_row(self):
        # the feed row of a reply is session.said; the owner's ⭐ on it stars the answer in "Questions" and lists it in
        # favourites; another emoji on the same row (one reaction per row) or none takes it off
        ix = t.Index()
        ix.feed({"seq": 1, "ts": NOW - 50, "type": "message.received", "entity": None,
                 "data": {"to": "a", "text": "Как конверсия?", "owner": True, "channel": "web"}})
        ix.feed({"seq": 2, "ts": NOW - 49, "type": "turn.started", "entity": "a", "data": {"marker": "m1"}})
        ix.feed({"seq": 3, "ts": NOW - 48, "type": "session.said", "entity": "a", "data": {"text": "Упала на 7%"}})
        ix.feed({"seq": 4, "ts": NOW - 47, "type": "turn.result", "entity": "a", "data": {"text": "Упала на 7%"}})
        st = state(sess("a"))
        react = lambda seq, target, emoji: ix.feed({"seq": seq, "ts": NOW - 40 + seq, "type": "message.reacted", "entity": "a",
                                                     "data": {"target": target, "emoji": emoji, "session": "a", "owner": True,
                                                              "quote": "Упала на 7%"}})
        self.assertEqual([(q["id"], q["star"], q["said"]) for q in t.build(st, ix, NOW)["questions"]], [("m1", False, 3)])
        react(5, "3", "⭐")
        react(6, "m1", "⭐")   # the owner's own message: listed, it is no answer
        v = t.build(st, ix, NOW)
        self.assertEqual([q["star"] for q in v["questions"]], [True])
        self.assertEqual([(f["target"], f["mine"]) for f in v["favs"]], [("m1", True), ("3", False)])
        react(7, "3", "👍")
        v = t.build(st, ix, NOW)
        self.assertEqual([q["star"] for q in v["questions"]], [False])
        self.assertEqual([f["target"] for f in v["favs"]], ["m1"])
        react(8, "m1", "")
        self.assertEqual(t.build(st, ix, NOW)["favs"], [])
        # an answer saved by an older module (no "said") finds its row again in the journal tail
        old = json_round(ix.saved())
        old["answers"][0]["said"] = None
        again = t.Index(old)
        for seq, kind, data in ((2, "turn.started", {"marker": "m1"}), (3, "session.said", {"text": "Упала на 7%"}),
                                (4, "turn.result", {"text": "Упала на 7%"})):
            again.feed({"seq": seq, "ts": NOW - 50 + seq, "type": kind, "entity": "a", "data": data})
        self.assertEqual(again.answers["m1"]["said"], 3)
        # the list survives a module restart
        react(9, "3", "⭐")
        self.assertEqual([f["target"] for f in t.build(st, t.Index(json_round(ix.saved())), NOW)["favs"]], ["3"])

    def turn(self, ix, seq, to, text, reply):
        ix.feed({"seq": seq, "ts": NOW - 100 + seq, "type": "message.received", "entity": None,
                 "data": {"to": to, "text": text, "owner": True, "channel": "web"}})
        ix.feed({"seq": seq + 1, "ts": NOW - 100 + seq + 1, "type": "turn.started", "entity": to, "data": {"marker": f"m{seq}"}})
        ix.feed({"seq": seq + 2, "ts": NOW - 100 + seq + 2, "type": "turn.result", "entity": to, "data": {"text": reply}})

    def test_reports_and_orders_are_not_questions(self):
        # review №3: half of "Questions" were the hub's reports of its move and the owner's orders to other sessions
        ix = t.Index()
        cases = [("Как дела с BF?", "Передал сессии black-friday. Она сверит статусы.", False),
                 ("Насколько они похожи на Notion?", "Сравнение поручил новому исполнителю, а не автору.", False),
                 ("Можно макеты в Sketch?", "Спросил карточкой q107856, как получить макеты.", False),
                 ("Почему не так?", "Дизайнер получил задачу переименовать кадры.", False),
                 ("Скажи сендеру чтобы позже 20:00 он не писал", "Сделано: не пишет после 20:00.", False),
                 ("Найди мне аккаунт где лимиты сброшены", "Нашёл: corp.", False),
                 ("короче вот, оставляем эти экраны https://figma.com/x?node-id=1", "Оставил.", False),
                 ("Скажи, как работает отбор?", "По тексту твоего вопроса.", True),
                 ("Почему тест красный?", "Сеть: передал файл в чат нечего.", True)]
        for i, (q, a, _) in enumerate(cases):
            self.turn(ix, 10 * (i + 1), "a", q, a)
        v = t.build(state(sess("a")), ix, NOW)
        got = {x["q"] for x in v["questions"]}
        self.assertEqual(got, {q for q, _, keep in cases if keep})
        self.assertNotIn("Передал", " ".join(x["title"] for x in v["review"]))   # a report is not a result to look at
        saved = json_round(ix.saved())   # answers saved under the old rules are sorted again on load
        for a in saved["answers"]:
            a["question"] = True
            a.pop("report", None)
        self.assertEqual({x["q"] for x in t.questions(state(sess("a")), t.Index(saved), {}, NOW)}, got)

    def test_review_of_a_turn_with_an_open_card_is_left_out(self):
        # review №6: "Нашёл ещё 18 ГБ… жду твоего «да»" repeated the open card of the same turn
        ix = t.Index()
        self.turn(ix, 10, "a", "почисти диск", "Нашёл ещё 18 ГБ, жду твоего «да»")
        st = state(sess("a", pending=[ask("r1", since=NOW - 89)]))
        self.assertEqual(t.build(st, ix, NOW)["review"], [])
        st = state(sess("a", pending=[ask("r1", since=NOW - 95)]))   # a card from before that turn: the result stays
        self.assertEqual(ids(t.build(st, ix, NOW), "review"), ["r:m10"])

    def test_two_hundred_char_title_is_clipped_for_the_list(self):
        long = "Очень длинный заголовок " * 10
        v = t.build(state(sess("a", pending=[ask("r1", question=long)])), t.Index(), NOW)
        self.assertLessEqual(len(v["now"][0]["title"]), 300)

    def test_the_working_on_line_is_a_dict_in_the_new_core_and_a_string_in_the_old(self):
        for recap, want in (({"text": "Берётся за сверку", "by": "model", "ts": NOW}, "Берётся за сверку"), ("Берётся за сверку", "Берётся за сверку"), (None, "")):
            st = state(sess("a", recap=recap, state="busy"), delegations={"d1": {"id": "d1", "state": "working", "session": "a", "context": "Сверить макет"}})
            self.assertEqual([p["recap"] for p in t.build(st, t.Index(), NOW)["progress"]], [want])

    def test_a_wait_is_shown_only_where_the_chat_has_a_place_for_it(self):
        ix = t.Index()
        ix.feed({"seq": 5, "ts": NOW - 100, "type": "session.said", "entity": "a", "data": {"text": "x"}})
        ix.feed({"seq": 6, "ts": NOW - 100, "type": "turn.result", "entity": "a", "data": {"text": "Готово.\n\nWaits for you: досмотреть стенд и сказать «да»"}})
        ix.feed({"seq": 7, "ts": NOW - 100, "type": "turn.result", "entity": "b", "data": {"text": "Готово, ждите."}})
        w = {"text": "владелец — просмотр", "ts": NOW - 200}
        st = state(sess("a", waiting=w), sess("b", waiting=w), sess("c", waiting=w, pending=[ask("r1")]))
        got = {i["who"]: i for i in t.build(st, ix, NOW)["now"] if i["kind"] == "wait"}
        self.assertEqual((got["a"]["drop"], got["a"]["row"], got["a"]["title"]), ("", 5, "Досмотреть стенд и сказать «да»"))
        self.assertEqual(got["b"]["drop"], "noask")
        self.assertEqual(got["c"]["drop"], "card")   # the session has a card: that is the item

    def test_a_wait_for_a_helper_or_another_session_is_not_the_owners(self):
        # the owner 01.12: "they do not wait for my word, it is a useless notification". `waiting` of the core has only
        # {text, ts}, no "whom": the label has to name the owner; a helper, another session, a schedule or CI is not him
        ix = t.Index()
        for seq, kind in ((5, "session.said"), (6, "turn.result")):   # the reply that the screenshot of the owner showed as an "ask"
            ix.feed({"seq": seq, "ts": NOW - 100, "type": kind, "entity": "a",
                     "data": {"text": "Жду итог сверки хронологии от своего помощника; как придёт, соберу разбор для владельца."}})
        for label in ("сверка хронологии (свой помощник)", "designer: макет значков в Figma; planner: две задачи",
                      "Directory: Under Review, проверка по расписанию directory-status до 06.12",
                      "hub: restart mod:todo", "ответ Анны Петровой про ключ (Teams) и сдача ap-demo",
                      "все 30 ушли; слежу за ответами (расписания replies); от владельца ничего не жду",
                      "проверка owner-manual-check каждые 5 мин разбудит",
                      "независимая итерация в Claude Design (агент работает), затем покажу владельцу карточкой",   # a recipient
                      "hub-dev: окно browser:mac для входа владельца", "с @owner ничего не шлём — владелец закрыл карточки без ответа"):
            it = t.build(state(sess("a", waiting={"text": label, "ts": NOW - 30})), ix, NOW)["now"][0]
            self.assertEqual((it["kind"], it["drop"]), ("wait", "other"), label)
        # the owner is named: a card, a look at a stand, his entry into a service, a plain "your word"
        for label in ("выбор владельца по итерации Claude Design, карточка q1001", "владелец — просмотр стенда :3300, TASK-9",
                      "владелец: вход в Google/GitHub в browser:mac; разбудит launch-lead",
                      "agent-atlas — итог пайплайна; владелец — просмотр стенда", "жду вашего слова по баннеру",
                      "waiting for the owner's answer", "ответа владельца про баннер"):
            it = t.build(state(sess("a", waiting={"text": label, "ts": NOW - 30})), ix, NOW)["now"][0]
            self.assertEqual(it["drop"], "", label)

    def test_footer_of(self):
        self.assertEqual(t.footer_of("a\n\nЖдёт вас: выбрать вариант"), "Выбрать вариант")
        self.assertEqual(t.footer_of("a\n\nWaits for you: nothing"), "")
        self.assertEqual(t.footer_of("a\n\nWaits for you: —"), "")


class ShortNames(unittest.TestCase):
    """Variant C "by kind" (owner 10.11): the group says the verb, a row says only the object — a short name of at most 60
    characters the module gives with every item, and a form question's own `header`."""

    def form(self, *qs, since=NOW - 60):
        return {"request_id": "r1", "tool": "AskUserQuestion", "since": since,
                "input": {"questions": [{"question": q, "header": h, "options": [{"label": "Да"}, {"label": "Нет"}]}
                                        for h, q in qs]}}

    def one(self, st, ix=None, key="now"):
        v = t.build(st, ix or t.Index(), NOW)
        return v[key][0]

    def test_a_form_question_gives_its_header_and_the_ask(self):
        q = ("Восемь объёмных концептов готовы, картинки в ленте по порядку 1A…4B. Вы сказали, что утвердите варианты. "
             "Беру в видео 1B «Клоны», тёмную сцену — ок? Можно выбрать несколько; если нужен другой, напишите в «Другое».")
        it = self.one(state(sess("a", pending=[self.form(("Видео", q))])))
        self.assertEqual(it["header"], "Видео")
        self.assertEqual(it["short"], "Беру в видео 1B «Клоны», тёмную сцену…")   # the question, at most seven words

    def test_a_card_with_a_recommended_answer_is_named_by_its_header_and_that_answer(self):
        req = self.form(("Модели", "Удалить голосовые модели? Они занимают 3,3 ГБ."))
        req["input"]["questions"][0]["options"] = [{"label": "Удалить, 3,3 ГБ (Рекомендую)", "description": "Освободит место"}, {"label": "Оставить"}]
        it = self.one(state(sess("a", pending=[req])))
        self.assertEqual(it["short"], "Модели: удалить, 3,3 ГБ")
        self.assertEqual(it["odesc"], ["Освободит место", ""])   # what each answer does, for the open row
        req["input"]["questions"][0].update(header="Restart", question="Нажмёте сейчас?")   # an answer that repeats the header says nothing: its description does
        req["input"]["questions"][0]["options"][0] = {"label": "Нажал «Restart» (Recommended)", "description": "Вернутся новый логотип и все наши правки. Я проверю снимком"}
        self.assertEqual(self.one(state(sess("a", pending=[req])))["short"], "Restart: вернутся новый логотип и все наши…")

    def test_several_questions_join_their_headers_once(self):
        it = self.one(state(sess("a", pending=[self.form(("Шапка", "Светлая?"), ("Цвет", "Синий?"), ("Шапка", "Фото?"))])))
        self.assertEqual(it["header"], "Шапка, Цвет")
        self.assertEqual(it["short"], "Светлая?")

    def test_a_card_without_header_has_none(self):
        it = self.one(state(sess("a", pending=[ask("r1", question="Удаляю кэш?")])))
        self.assertEqual((it["header"], it["short"]), ("", "Удаляю кэш?"))

    def test_four_hundred_chars_give_sixty_cut_by_words(self):
        long = "Залил финальные макеты онбординга в общий файл команды, но три экрана подписаны не по шаблону " * 4 + \
               "и разработчики возьмут старые кнопки, если оставить так, переименовываю сам без дизайнера и отмечаю в описании"
        it = self.one(state(sess("a", pending=[self.form(("Онбординг", long))])))
        self.assertGreater(len(long), 400)
        self.assertLessEqual(len(it["short"]), 60)
        self.assertTrue(it["short"].endswith("…"), it["short"])
        self.assertIn(it["short"][:-1].split()[-1], long.split())   # the cut falls between words

    def test_every_kind_has_its_object(self):
        st = state(sess("a", pending=[{"request_id": "p1", "tool": "Bash", "since": NOW - 5,
                                       "input": {"command": "docker compose up -d"}}]),
                   sess("b", requests=[{"tool": "browser:mac", "state": "needs-owner", "since": NOW - 9, "why": "кадры"}],
                        waiting={"text": "жду, когда владелец войдёт в GitLab в Chrome; потом соберу токен", "ts": NOW - 30}),
                   mcp_waits={"atlassian": {"": {"since": NOW - 7}}},
                   feeds={"todo": [{"id": "p5", "by": "c", "ts": NOW - 3,
                                    "text": "Подтверди оплату сервиса в почте\nПисьмо от billing, кнопка Confirm"}]})
        st["sessions"]["b"]["mcp_waits"] = {"atlassian": ""}
        got = {x["kind"]: x["short"] for x in t.build(st, t.Index(), NOW)["now"]}
        self.assertEqual(got, {"perm": "Bash: docker compose up -d", "tool": "browser:mac", "mcp": "atlassian",
                               "wait": "Владелец войдёт в GitLab в Chrome", "action": "Подтверди оплату сервиса в почте"})
        # "жду" goes only where the rest reads on its own; a hub number in brackets goes
        for label, want in (("Жду подключения browser:mac (334125); страница входа открыта", "Жду подключения browser:mac"),
                            ("жду: ответ про баннер — какой цвет", "Ответ про баннер"), ("ответа владельца про баннер", "Ответа владельца про баннер")):
            it = self.one(state(sess("b", waiting={"text": label, "ts": NOW - 30})))
            self.assertEqual(it["short"], want, label)

    def test_a_result_to_look_at_is_its_first_sentence(self):
        ix = t.Index()
        for e in ({"seq": 1, "ts": NOW - 50, "type": "message.received", "entity": None,
                   "data": {"to": "a", "text": "сделай графики токенов", "owner": True, "channel": "web"}},
                  {"seq": 2, "ts": NOW - 40, "type": "turn.started", "entity": "a", "data": {"marker": "m1"}},
                  {"seq": 3, "ts": NOW - 30, "type": "turn.result", "entity": "a",
                   "data": {"text": "Собрал страницу с графиками. Ссылка внутри, данные за неделю.\n\nПодробно…"}}):
            ix.feed(e)
        it = self.one(state(sess("a")), ix, key="review")
        self.assertEqual(it["short"], "Собрал страницу с графиками.")


@unittest.skipUnless(os.path.exists(os.path.join(os.environ.get("TODO_REPLAY") or "/nonexistent", "journal.jsonl")),
                     "TODO_REPLAY=<folder with a journal copy> is not set")
class Replay(unittest.TestCase):
    """A copy of a real hub journal, event by event: no duplicates, no losses, a closed card leaves."""

    def test_replay(self):
        from core import journal, owner, reducer
        events = journal.read(os.path.join(os.environ["TODO_REPLAY"], "journal.jsonl"))
        tail = int(os.environ.get("TODO_REPLAY_TAIL") or 15000)
        head, rest = events[:-tail], events[-tail:]
        st = reducer.replay(head)
        ix = t.Index()
        for e in head:
            ix.feed(e)
        closed = {}   # request id -> seq of the event that closed it
        checks = losses = 0
        for n, (ev, known) in enumerate(reducer.verdicts(rest)):
            if ev["type"] == "core.snapshot" and (ev.get("data") or {}).get("state"):
                st = reducer.restore(ev)
            else:   # as the module does: in place, the verdict from the next line
                st, _, _ = reducer.reduce(st, ev, known)
            ix.feed(ev)
            d = ev.get("data") or {}
            if ev["type"] in ("permission.answered", "question.withdrawn", "ask.expired") and d.get("request_id"):
                closed[d["request_id"]] = ev["seq"]
            interesting = ev["type"] in ("permission.requested", "permission.answered", "question.withdrawn",
                                         "question.shown", "tools.requested", "tools.granted", "tools.approved",
                                         "session.waiting", "ext.post", "turn.result", "owner.seen")
            if not interesting and n % 200:
                continue
            now = ev["ts"]
            v = t.build(st, ix, now)
            checks += 1
            every = [x["id"] for k in ("now", "review", "later", "done") for x in v[k]]
            self.assertEqual(len(every), len(set(every)), f"duplicate at seq {ev['seq']}")
            self.assertEqual(len({q["id"] for q in v["questions"]}), len(v["questions"]))
            got = set(every)
            # no losses: every open card of the core is an item (only the first permission of a session is shown)
            for name, s in st["sessions"].items():
                if s["state"] == "removed":
                    continue
                reqs = (s.get("pending") or []) + owner.open_asks(s, now)
                perms = [r for r in reqs if r.get("tool") != "AskUserQuestion"][:1]
                for r in [r for r in reqs if r.get("tool") == "AskUserQuestion"] + perms:
                    if f"q:{name}:{r['request_id']}" not in got:
                        losses += 1
                for r in s.get("requests") or []:
                    if r["state"] == "needs-owner":
                        self.assertIn(f"t:{name}:{r['tool']}", got)
            # a closed card leaves at once
            for x in v["now"]:
                if x["kind"] in ("asked", "perm") and x["request_id"] in closed:
                    still = any(r.get("request_id") == x["request_id"]
                                for r in (st["sessions"][x["who"]].get("pending") or [])
                                + owner.open_asks(st["sessions"][x["who"]], now))
                    self.assertTrue(still, f"closed card {x['id']} is still an item at seq {ev['seq']}")
        self.assertEqual(losses, 0)
        self.assertGreater(checks, 50)
        # the index answered each owner message once, by the session it went to
        tos = {f"m{e['seq']}": (e["data"].get("to") or "hub") for e in events if e["type"] == "message.received"}
        for mid, a in ix.answers.items():
            self.assertEqual(a["who"], tos[mid])
        self.follow(events, head, rest)
        print(f"\nreplay: {len(rest)} events, {checks} builds, {len(ix.answers)} answers, "
              f"{sum(a['question'] for a in ix.answers.values())} questions", file=sys.stderr)


    def follow(self, events, head, rest):  # noqa: ARG002
        """The module's follower folds batches of any size in place and holds the last line for its verdict: the state
        it ends with is the core's (cards, tools, waits of every session)."""
        import random
        import tempfile
        from core import journal, reducer
        os.environ.setdefault("HUB_MODULE", "todo")
        os.environ["HUB_STATE_DIR"] = tempfile.mkdtemp()
        import main
        live = main.Live(os.environ["HUB_STATE_DIR"])
        # a fold in place changes the snapshot event's own dicts: each run starts from its own reading of the journal
        fresh = lambda: journal.read(os.path.join(os.environ["TODO_REPLAY"], "journal.jsonl"))
        ev1, ev2 = fresh(), fresh()
        head, rest = ev1[:len(head)], ev1[len(head):]
        live.state = reducer.replay(head)
        rnd, i = random.Random(7), 0
        while i < len(rest):
            n = rnd.choice((1, 1, 2, 5, 40))
            live._fold(rest[i:i + n])
            i += n
        live._fold([], flush=True)
        want = reducer.fold(reducer.replay(ev2[:len(head)]), ev2[len(head):])   # the same lines in one pass
        pick = lambda st: {n: (s.get("state"), [r.get("request_id") for r in s.get("pending") or []],
                               [a.get("request_id") for a in s.get("asks") or []], s.get("requests"), s.get("waiting"))
                           for n, s in st["sessions"].items()}
        self.assertEqual(pick(live.state), pick(want))
        self.assertEqual(live.state["seq"], want["seq"])


if __name__ == "__main__":
    unittest.main()
