"""Tests of the "In progress" tab: the track in both formats (with the "Состояние"/"Статус" columns and without), the
direction boards, the errors (a missing or broken track is an error, not an empty list), the reading by mtime.

Run: python3 -m unittest discover -s tests
"""
import datetime
import os
import shutil
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import ongoing as o  # noqa: E402

NOW = time.mktime(datetime.datetime(2026, 11, 11, 12, 0).timetuple())
SESSIONS = {"atlas", "launch", "search", "sender", "plugin"}

HEAD_NEW = "| # | Что | У кого | Следующий шаг | Движение | Состояние | Статус |\n|---|---|---|---|---|---|---|\n"
HEAD_OLD = "| # | Что | У кого | Следующий шаг | Движение |\n|---|---|---|---|---|\n"

ROWS_OWNER = [
    ("4", "**Atlas: UI v2** (ABC-101, главное)", "atlas; landing", "MR !44–!48 готовы. Владелец: посмотреть стенд, потом ревью и мерж разработчикам", "04.11", "ждёт владельца", "Посмотреть стенд 3300, MR готовы"),
    ("3", "**Gallery: мобильная оплата** (аудит, вне Jira)", "владелец", "Аудит сделан. Владелец: решить, кому из разработчиков отдать, и продолжить", "03.11", "ждёт владельца", "Решить, какому разработчику отдать"),
    ("18", "**Запуск в App Store**", "launch", "Пост 19.11 в 11:00. Держат: открытие репо 17.11", "06.11", "идёт у агента", "Пост 19.11, репо открывают 17.11"),
]
ROWS_FREE = [
    ("10", "**Окно пароля после оплаты** (IT-423)", "QA, затем Олег", "10.11 баги QA исправлены, задача снова в QA. Мерж за Олегом", "10.11", "на ревью", "Снова в QA, потом мерж Олега"),
    ("13", "**Флоу пароля в плагине** (IT-376)", "—", "Ждёт SSO: минимальная длина пароля", "30.10", "стоит", "Ждёт SSO"),
    ("16", "**Telegram-сендер**", "sender", "Сессия собирает базы ответивших в прошлый раз", "05.11", "идёт у агента", "Собирает базы"),
    ("14", "**Правки по /catalog** (IT-832, 834, 859; IT-833 у Кати)", "search (баги), Пётр Смирнов (ревью)", "!2658 на ревью у Петра. Мерж за ним", "10.11", "на ревью", "Ревью Петра"),
]


def track(rows_owner=ROWS_OWNER, rows_free=ROWS_FREE, new=True):
    head = HEAD_NEW if new else HEAD_OLD
    def line(r):
        return "| " + " | ".join(r if new else r[:5]) + " |\n"
    return ("# Открытые дела: трек\n\n_Ведёт сессия plan. Обновлено: 11.11 10:00_\n\n## Ждут владельца\n\n" + head +
            "".join(map(line, rows_owner)) + "\n## Движутся без владельца\n\n" + head + "".join(map(line, rows_free)) +
            "\n## Отложено\n\n- **Что-то**: в бэклоге.\n")


def by_id(got):
    return {t["id"]: t for t in got["tasks"]}


class TrackWithColumns(unittest.TestCase):
    def setUp(self):
        self.got = o.parse_track(track(), NOW, SESSIONS)
        self.t = by_id(self.got)

    def test_format_and_updated(self):
        self.assertEqual(self.got["format"], "columns")
        self.assertEqual(self.got["updated"], "11.11 10:00")
        self.assertEqual(len(self.got["tasks"]), 7)

    def test_group_comes_from_the_state_column_not_the_table(self):
        g = {k: v["group"] for k, v in self.t.items()}
        self.assertEqual(g, {"track:4": "you", "track:3": "you", "track:18": "agents", "track:10": "devs",
                             "track:13": "stuck", "track:16": "agents", "track:14": "devs"})

    def test_status_is_the_status_column(self):
        self.assertEqual(self.t["track:4"]["status"], "Посмотреть стенд 3300, MR готовы")
        self.assertEqual(self.t["track:13"]["status"], "Ждёт SSO")

    def test_product_title_and_keys(self):
        t = self.t["track:4"]
        self.assertEqual((t["product"], t["title"]), ("Atlas", "UI v2 (ABC-101)"))
        self.assertEqual(self.t["track:3"]["product"], "Gallery")
        self.assertEqual(self.t["track:3"]["title"], "Мобильная оплата")   # a note in brackets is not a key
        self.assertEqual(self.t["track:14"]["title"], "Правки по /catalog (IT-832, 834, 859)")
        self.assertEqual(self.t["track:18"]["product"], "")

    def test_a_phrase_before_the_colon_is_not_a_product(self):
        p, t = o.title_of("**Боковая панель /catalog: Free, группы** (IT-1267 сайдбар)")
        self.assertEqual((p, t), ("", "Боковая панель /catalog: Free, группы (IT-1267)"))

    def test_holders(self):
        self.assertEqual((self.t["track:4"]["holder"], self.t["track:4"]["holder_kind"]), ("atlas", "session"))
        self.assertEqual(self.t["track:3"]["holder_kind"], "owner")
        self.assertEqual((self.t["track:10"]["holder"], self.t["track:10"]["holder_kind"]), ("Олег", "person"))
        self.assertEqual((self.t["track:13"]["holder"], self.t["track:13"]["holder_kind"]), ("", "none"))
        t = self.t["track:14"]   # the reviewer holds it, the chat is the session's
        self.assertEqual((t["holder"], t["session"]), ("Пётр Смирнов", "search"))

    def test_next_step_only_for_the_owner(self):
        self.assertEqual(self.t["track:4"]["next"], "Посмотреть стенд, потом ревью и мерж разработчикам")
        self.assertEqual(self.t["track:3"]["next"], "Решить, кому из разработчиков отдать, и продолжить")
        self.assertEqual(self.t["track:18"]["next"], "")

    def test_moved(self):
        self.assertEqual(datetime.date.fromtimestamp(self.t["track:4"]["moved"]), datetime.date(2026, 11, 4))
        # 30.10 in November is this year; 20.12 in January is last year
        jan = time.mktime(datetime.datetime(2027, 1, 5).timetuple())
        self.assertEqual(datetime.date.fromtimestamp(o.moved_at("20.12", jan)), datetime.date(2026, 12, 20))
        self.assertIsNone(o.moved_at("—", NOW))
        self.assertIsNone(o.moved_at("31.02", NOW))

    def test_source(self):
        self.assertEqual(self.t["track:10"]["src"], {"kind": "track", "table": "Движутся без владельца", "n": "10"})

    def test_an_unknown_state_word_falls_back(self):
        rows = [ROWS_OWNER[0][:5] + ("непонятно", "x")]
        got = by_id(o.parse_track(track(rows, []), NOW, SESSIONS))
        self.assertEqual(got["track:4"]["group"], "you")   # the owner's table


class TrackWithoutColumns(unittest.TestCase):
    """The fallback rule: the owner's table → you, a step at a person with MR/review/merge → devs, "ждёт"/"отложено" →
    stuck, the rest → the agents; the status is the step's first phrase by words up to 60."""

    def setUp(self):
        self.got = o.parse_track(track(new=False), NOW, SESSIONS)
        self.t = by_id(self.got)

    def test_format(self):
        self.assertEqual(self.got["format"], "fallback")

    def test_groups(self):
        g = {k: v["group"] for k, v in self.t.items()}
        self.assertEqual(g, {"track:4": "you", "track:3": "you", "track:18": "you", "track:10": "devs",
                             "track:13": "stuck", "track:16": "agents", "track:14": "devs"})

    def test_status_is_the_first_phrase(self):
        self.assertEqual(self.t["track:4"]["status"], "MR !44–!48 готовы")
        self.assertEqual(self.t["track:18"]["status"], "Пост 19.11 в 11:00")   # a date or time does not end it
        self.assertEqual(self.t["track:16"]["status"], "Сессия собирает базы ответивших в прошлый раз")

    def test_a_long_step_is_cut_by_words(self):
        step = "Очень длинный шаг " + "слово " * 200
        got = o.parse_track(track([("1", "**Задача**", "launch", step, "01.11")], [], new=False), NOW, SESSIONS)
        t = got["tasks"][0]
        self.assertLessEqual(len(t["status"]), o.STATUS_MAX + 1)
        self.assertTrue(t["status"].endswith("…"))
        self.assertFalse(t["status"][:-1].endswith(" "))
        self.assertEqual(t["step"], o.plain(step))


class Broken(unittest.TestCase):
    def test_empty(self):
        with self.assertRaises(o.TrackError):
            o.parse_track("  \n", NOW)

    def test_no_table(self):
        with self.assertRaises(o.TrackError):
            o.parse_track("# Трек\n\nПросто текст | с чертой\n", NOW)

    def test_tables_without_rows_are_nothing_in_progress(self):
        got = o.parse_track("## Ждут владельца\n\n" + HEAD_NEW + "\n## Движутся без владельца\n\n" + HEAD_NEW, NOW)
        self.assertEqual((got["tasks"], got["format"]), ([], "columns"))

    def test_a_short_row_does_not_crash(self):
        got = o.parse_track("## Ждут владельца\n\n" + HEAD_NEW + "| 1 | **Одно** |\n", NOW)
        self.assertEqual(got["tasks"][0]["holder_kind"], "none")


class Reader(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        self.path = os.path.join(self.dir, "open-tasks.md")
        self.t = [0.0]

    def reader(self):
        return o.Track(self.path, every=10, clock=lambda: self.t[0])

    def test_missing_is_an_error(self):
        got = o.view(self.reader().get(NOW), [], SESSIONS, NOW)
        self.assertIn("не найден", got["error"])
        self.assertEqual(got["tasks"], [])

    def test_broken_is_an_error(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("# нет таблиц\n")
        got = self.reader().get(NOW)
        self.assertIn("не разобрать", got["error"])

    def test_not_utf8_is_an_error(self):
        with open(self.path, "wb") as f:
            f.write(b"\xff\xfe\x00| a |")
        self.assertIn("UTF-8", self.reader().get(NOW)["error"])

    def test_reads_again_only_after_every_and_a_change(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(track())
        r = self.reader()
        self.assertEqual(len(r.get(NOW, SESSIONS)["tasks"]), 7)
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(track(ROWS_OWNER[:1], ROWS_FREE[:1]))
        os.utime(self.path, ns=(time.time_ns() + 10**9, time.time_ns() + 10**9))
        self.t[0] = 5
        self.assertEqual(len(r.get(NOW, SESSIONS)["tasks"]), 7)   # within EVERY: the disk is not looked at
        self.t[0] = 11
        self.assertEqual(len(r.get(NOW, SESSIONS)["tasks"]), 2)


BOARD = """---
id: TASK-{n}
title: {title}
status: {status}
updated_date: '2026-11-10 13:25'
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
{desc}
<!-- SECTION:DESCRIPTION:END -->
"""


class Boards(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def put(self, slug, n, title, status="In Progress", desc="Первая фраза описания. Вторая."):
        base = os.path.join(self.dir, slug, "backlog", "tasks")
        os.makedirs(base, exist_ok=True)
        with open(os.path.join(base, f"task-{n} - x.md"), "w", encoding="utf-8") as f:
            f.write(BOARD.format(n=n, title=title, status=status, desc=desc))

    def test_in_progress_only_and_not_the_archive(self):
        self.put("launch", 2, "Скринкаст продукта для App Store")
        self.put("launch", 3, "Готовое", status="Done")
        self.put("_archive", 1, "Старое")
        got = o.Boards(self.dir).get()
        self.assertEqual([(b["slug"], b["task"], b["title"]) for b in got],
                         [("launch", "TASK-2", "Скринкаст продукта для App Store")])
        self.assertEqual(datetime.date.fromtimestamp(got[0]["updated"]), datetime.date(2026, 11, 10))
        self.assertEqual(got[0]["desc"], "Первая фраза описания. Вторая.")

    def test_a_board_task_in_the_track_is_not_repeated(self):
        self.put("atlas", 13, "Срез: UI v2 LightV2A в коде платформы")
        self.put("launch", 2, "Скринкаст продукта для App Store")   # two common words with "Запуск в App Store"
        self.put("search", 4, "Ещё одна задача (IT-832)")             # a key of the track
        tr = o.parse_track(track(), NOW, SESSIONS)
        got = o.view(tr, o.Boards(self.dir).get(), SESSIONS, NOW)
        boards = [t for t in got["tasks"] if t["src"]["kind"] == "board"]
        self.assertEqual([t["title"] for t in boards], ["Скринкаст продукта для App Store"])
        b = boards[0]
        self.assertEqual((b["group"], b["holder"], b["session"], b["status"]), ("agents", "launch", "launch", "Первая фраза описания"))
        self.assertEqual(got["tracked"], 7)
        self.assertEqual(got["counts"], {"you": 2, "devs": 2, "stuck": 1, "agents": 3})

    def test_order(self):
        got = o.view(o.parse_track(track(), NOW, SESSIONS), [], SESSIONS, NOW)
        ids = [t["id"] for t in got["tasks"]]
        # you: the oldest first (03.11 before 04.11); devs by person; agents: the freshest first
        self.assertEqual(ids, ["track:3", "track:4", "track:10", "track:14", "track:13", "track:18", "track:16"])


class Many(unittest.TestCase):
    def test_forty_tasks_and_a_900_letter_step(self):
        step = ("Шаг на девятьсот знаков, " * 40)[:900]
        rows = [(str(k), f"**Задача номер {k}**", "launch" if k % 3 else "", step, "01.11", "идёт у агента" if k % 2 else "стоит", "")
                for k in range(40)]
        got = o.view(o.parse_track(track([], rows), NOW, SESSIONS), [], SESSIONS, NOW)
        self.assertEqual(got["total"], 40)
        self.assertEqual(len({t["id"] for t in got["tasks"]}), 40)
        for t in got["tasks"]:
            self.assertLessEqual(len(t["status"]), o.STATUS_MAX + 1)
            self.assertEqual(len(t["step"]), len(o.plain(step)))


RELEASE = (
    "## Релиз 19.11\n\n_App Store 19.11. Обновлено: 17.11 15:00 (итог release-status). После 19.11 блок убрать._\n\n"
    "| Пункт | Готово | Что мешает | Следующий шаг |\n|---|---|---|---|\n"
    "| **Тема Clean** | % не считается | 17 PR у Оли, влито 0 | Оля вливает серию |\n"
    "| Лендинг | ~70% | noindex стоит, [репо](https://x.test/r) закрыт | Твоя оценка v34 |\n"
    "| Видео | ~40% | `hero` не выбран | Выбрать hero |\n\n"
    "**Решения за тобой:**\n- репо закрыто: переносить запуск;\n- «да» на снятие noindex 18.11;\n- тексты 18.11 в 12:00.\n\n")


def with_release(release=RELEASE):
    t = track()
    return t.replace("## Ждут владельца", release + "## Ждут владельца", 1)


class ReleaseBlock(unittest.TestCase):
    def test_section_is_parsed(self):
        rel = o.parse_track(with_release(), NOW, SESSIONS)["release"]
        self.assertEqual(rel["title"], "Релиз 19.11")
        self.assertEqual(rel["updated"], "17.11 15:00")
        self.assertEqual([r["item"] for r in rel["rows"]], ["Тема Clean", "Лендинг", "Видео"])
        self.assertEqual(rel["rows"][0], {"item": "Тема Clean", "done": "% не считается", "block": "17 PR у Оли, влито 0",
                                          "step": "Оля вливает серию"})
        self.assertEqual(rel["decisions"], ["репо закрыто: переносить запуск", "«да» на снятие noindex 18.11", "тексты 18.11 в 12:00"])

    def test_text_only_no_markdown(self):
        rows = o.parse_track(with_release(), NOW, SESSIONS)["release"]["rows"]
        self.assertEqual(rows[0]["item"], "Тема Clean")                    # no **
        self.assertEqual(rows[1]["block"], "noindex стоит, репо закрыт")    # a link is its words
        self.assertEqual(rows[2]["block"], "hero не выбран")                # no backticks

    def test_tasks_are_not_tgalleryed(self):
        plain_ = o.parse_track(track(), NOW, SESSIONS)
        got = o.parse_track(with_release(), NOW, SESSIONS)
        self.assertNotIn("release", plain_)
        self.assertEqual(got["tasks"], plain_["tasks"])
        self.assertEqual((got["format"], got["updated"]), ("columns", "11.11 10:00"))
        self.assertEqual(len(got["tasks"]), 7)

    def test_no_section_no_field(self):
        self.assertNotIn("release", o.parse_track(track(), NOW, SESSIONS))
        self.assertIsNone(o.parse_release(track()))
        self.assertNotIn("release", o.view(o.parse_track(track(), NOW, SESSIONS), [], SESSIONS, NOW))

    def test_broken_table_no_field_and_tasks_stay(self):
        for bad in (RELEASE.replace("| Пункт |", "| Элемент |"),   # no key columns
                    RELEASE.split("| Пункт")[0] + "Таблицу потеряли.\n",                              # no table
                    RELEASE.split("|---|---|---|---|\n")[0] + "|---|---|---|---|\n\n"):               # no rows
            got = o.parse_track(with_release(bad), NOW, SESSIONS)
            self.assertNotIn("release", got)
            self.assertEqual(len(got["tasks"]), 7)

    def test_short_rows_and_no_decisions(self):
        short = RELEASE.split("**Решения")[0].replace("| Видео | ~40% | `hero` не выбран | Выбрать hero |", "| Видео | ~40% |")
        rel = o.parse_track(with_release(short), NOW, SESSIONS)["release"]
        self.assertEqual(rel["decisions"], [])
        self.assertEqual(rel["rows"][2], {"item": "Видео", "done": "~40%", "block": "", "step": ""})

    def test_no_update_time(self):
        rel = o.parse_track(with_release(RELEASE.replace("Обновлено: 17.11 15:00", "")), NOW, SESSIONS)["release"]
        self.assertEqual(rel["updated"], "")

    def test_view_passes_it_on(self):
        v = o.view(o.parse_track(with_release(), NOW, SESSIONS), [], SESSIONS, NOW)
        self.assertEqual(len(v["release"]["rows"]), 3)

    def test_the_live_track_shape(self):
        # the same shape as the real track: the release table sits above the tables with a "Что" column
        text = with_release()
        self.assertLess(text.index("## Релиз"), text.index("## Ждут владельца"))
        self.assertEqual(len(o.parse_track(text, NOW, SESSIONS)["tasks"]), 7)


if __name__ == "__main__":
    unittest.main()
