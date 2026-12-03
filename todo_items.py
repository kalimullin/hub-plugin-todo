"""Items of the "To do" and "Questions" views, built from the core state and the journal events.

Pure functions and a small event index: no I/O here, so a journal replay in tests runs the same code as the module.

- `Index` folds journal events into what the core state does not keep: the owner's messages, the session reply that
  answered each one (the result of the turn the message started or was inserted into) and the files sent in that turn.
- `build(state, index, now)` gives the views: what waits for the owner now (cards, permissions, tools, sign-ins, "waits
  for your word", explicit "do it by hand" posts, task results to look at), deferred, done, the work at the agents, and the
  question list. The owner's marks (done, deferred, starred, archived) come from the module's own state in the core state
  (`mods.todo`), so a replay sees exactly what the page saw.
"""
import re

MOD = "todo"
FEED = "todo"            # plugin channel: `hub post todo "<title>\n<note>"` from a session is a "do it by hand" item
DAY = 86400
REVIEW_DAYS = 7          # task results older than this are not offered to look at
QUESTION_DAYS = 30       # answers kept in the question list
QUESTIONS_MAX = 300
BODY_MAX = 6000
DONE_KEEP = 3 * DAY      # how long a "done" mark is kept (the "Done" list shows the last day)
LATER_KEEP = 30 * DAY    # a deferred mark of an item that is gone is dropped after this
QUIET = {"", "—", "-", "–"}
BLOCKERS = ("perm", "tool", "mcp")
TICKABLE = ("a", "r")    # id prefixes a tick closes by itself (and "Undo" opens again): "do it by hand", a result to look
                         # at. Everything else a session waits for gets an answer first ("Не нужно" in words, a deny), the
                         # tick only records it: a done mark never hides an item that is still open
KIND_OF = {"a": "action", "r": "review", "q": "asked", "t": "tool", "w": "wait", "m": "mcp"}
ORDER = {"perm": 0, "tool": 1, "mcp": 2, "asked": 3, "action": 4, "wait": 5}

# --- the owner's text: a question (information) or a task ---------------------------------------------------------

_TASK = re.compile(r"^(?:please\s+)?(?:do|make|run|fix|add|remove|delete|build|write|create|deploy|publish|send|"
                   r"push|merge|update|install|rename|revert|continue|draw|change|enable|disable|stop|restart)\b", re.I)
_TASK_RU = re.compile(r"^(?:ну\s+|так\s+|давай\s+|пожалуйста\s+)?(?:сделай|сделайте|запусти|исправь|почини|добавь|"
                      r"поставь|убери|удали|перенеси|собери|напиши|переделай|обнови|подключи|выкати|опубликуй|отправь|"
                      r"запушь|закоммить|влей|смерджи|создай|заведи|настрой|переименуй|верни|откати|продолжай|продолжи|"
                      r"доделай|доведи|оформи|нарисуй|сгенерируй|поменяй|замени|включи|выключи|останови|перезапусти)",
                      re.I)
# "tell X to…", "ask X…", "find me…": work for a session, not information for the owner (the question words after
# "скажи" — "скажи, как…" — keep it a question)
_ORDER_RU = re.compile(r"^(?:ну\s+|так\s+|давай\s+|пожалуйста\s+)?(?:(?:скажи|передай|попроси|поручи|напомни)\s+"
                       r"(?!(?:,\s*|мне\s+)?(?:как|почему|зачем|что|чем|сколько|где|когда|кто|как[а-я]+|можно|есть|"
                       r"нужно|надо|правда|ли)\b)[а-яё-]+|найди\s+мне)\b", re.I)
_ORDER = re.compile(r"^(?:please\s+)?(?:(?:tell|ask|remind)\s+(?!me\b|us\b)\w+\s+to\b|find\s+me\b)", re.I)
_URL = re.compile(r"\b(?:https?|file)://\S+")
_ASK = re.compile(r"^(?:а\s+|и\s+|так\s+|слушай,?\s+|скажи,?\s+)?(?:как|почему|зачем|что|чем|сколько|где|когда|кто|какой|"
                  r"какая|какое|какие|каких|какую|чей|куда|откуда|можно\s+ли|есть\s+ли|нужно\s+ли|надо\s+ли|правда\s+ли|"
                  r"скажи|расскажи|объясни|сравни|проверь|посмотри|найди|узнай|напомни|подскажи|оцени|what|why|how|"
                  r"which|who|when|where|is|are|can|could|should|does|do\s+we|tell|explain|compare|check|find|look)\b",
                  re.I)


def is_question(text):
    """A rough rule without a model: the owner asks for information (an answer, a choice, a fact check), not for work.
    An imperative start is a task even with "?"; a question mark or a question word at the start is a question."""
    t = (text or "").strip()
    if not t or t.startswith("/"):
        return False
    head = _URL.sub(" ", t[:400])   # a "?" inside a link is not a question
    if _TASK_RU.match(head) or _ORDER_RU.match(head) or _ORDER.match(head) or (_TASK.match(head) and not _ASK.match(head)):
        return False
    return "?" in head or bool(_ASK.match(head))


# a reply that only reports the hub's move (handed over, asked with a card): not an answer to read, the answer comes later
_REPORT = re.compile(r"^(?:(?:я\s+)?(?:передал|передала|переслал|переслала|поручил|поручила|отдал|отдала)\b|"
                     r"(?:спросил|спросила|задал|задала)\s+(?:тебя\s+)?карточк|(?:\S+\s+){0,3}(?:получил|получила|получили)\s+"
                     r"задачу\b|(?:passed|handed|delegated|forwarded)\b|asked\s+(?:you\s+)?(?:with\s+|in\s+)?a\s+card)", re.I)
_REPORT_IN = re.compile(r"\b(?:поручил|поручила|передал|передала)\s*(?:…|\.\.\.|$|\s+(?:(?:новому|свежему|другому|отдельному)\s+)?(?:сессии|исполнителю|агенту|"
                        r"дизайнеру|hub-|[a-z][a-z0-9]*-[a-z0-9-]+))", re.I)


def is_report(reply):
    """The reply's first sentence only says where the work went ("Передал сессии X…", "…поручил…", "Спросил
    карточкой…"): the hub's move, not an answer. A rule by text, without a model."""
    line = first_line(reply)
    sentence = re.split(r"(?<=[.!?:])\s", line, maxsplit=1)[0]
    return bool(_REPORT.match(line) or _REPORT_IN.search(sentence))


# --- text helpers ---------------------------------------------------------------------------------------------------

_MD = re.compile(r"[*_`#>]+|\[([^\]]*)\]\([^)]*\)")


def plain(text):
    """A line of markdown as plain text: links keep their words, emphasis and code marks go."""
    return re.sub(r"\s+", " ", _MD.sub(lambda m: m.group(1) or "", text or "")).strip()


def first_line(text):
    for line in (text or "").splitlines():
        line = plain(line)
        if line and not line.startswith("HANDOFF"):
            return line
    return ""


def clip(text, n):
    text = text or ""
    if len(text) <= n:
        return text
    cut = text[:n - 1]
    sp = cut.rfind(" ")
    return (cut[:sp] if sp > n * 0.6 else cut).rstrip(" ,.;:—-") + "…"


def clip_tail(text, n):
    """A long question keeps its end: the question itself is usually the last sentence ("…Делаю?")."""
    text = text or ""
    if len(text) <= n:
        return text
    tail = text[-(n - 1):]
    sp = tail.find(" ")
    return "…" + (tail[sp + 1:] if 0 <= sp < n * 0.4 else tail).lstrip(" ,.;:—-")


SHORT = 60   # the short name of an item (variant C "by kind"): the object of the group's verb, cut by words


def sentences(text):
    """A text as sentences: a cut at . ! ? … followed by a capital, a digit or a quote."""
    t = plain(text).lstrip("…").strip()
    return [x.strip() for x in re.split(r"(?<=[.!?…])\s+(?=[«\"A-ZА-ЯЁ0-9])", t) if x.strip()]


def ask_part(text):
    """The question itself in a card's text: the last sentence with "?", else the last sentence."""
    s = sentences(text)
    return next((x for x in reversed(s) if x.rstrip("»\"\')").endswith("?")), s[-1] if s else "")


# "жду, когда владелец войдёт…" → "Владелец войдёт…"; "Жду подключения X" stays whole (without "жду" the rest is a
# fragment); a hub number in brackets, "(334125)", says nothing to the owner
_WAIT_HEAD = re.compile(r"^(?:жду|ждём|ждем)\s*(?:[:,]\s*(?:(?:когда|пока|что)\s+)?|(?:когда|пока)\s+)|^waiting\s+for\s*:\s*", re.I)
_HUB_NO = re.compile(r"\s*\((?:[mqd#])?\d{4,}\)")


def first_clause(text):
    """The first part of a label: up to ";", " — ", ", затем", ". " (when that part says something on its own)."""
    t = (text or "").strip()
    part = re.split(r";| — |, затем |, потом |\. ", t, maxsplit=1)[0].strip()
    return part if len(part) >= 12 else t


def short_of(it):
    """What a row of variant C says after its group's verb ("Подключить инструменты" → "browser:mac"): one rule per kind,
    at most SHORT characters, cut by words."""
    k = it.get("kind")
    if k == "tool":
        return it.get("tool") or it.get("title") or ""
    if k == "mcp":
        return it.get("server") or it.get("title") or ""
    if k == "perm":
        tool, what = it.get("tool") or "", it.get("title") or ""
        return clip(f"{tool}: {what}" if what and what != tool else tool or what, SHORT)
    if k == "asked":
        return clip(ask_part(it.get("question") or it.get("title")), SHORT)
    if k == "wait":   # the session's own label says what it waits for; its ask from the reply is the full text
        label = _HUB_NO.sub("", _WAIT_HEAD.sub("", plain(it.get("note") or it.get("title") or "")))
        label = first_clause(label)
        return clip(label[:1].upper() + label[1:], SHORT)
    if k == "review":
        return clip((sentences(it.get("lead") or it.get("title")) or [""])[0], SHORT)
    return clip(plain(it.get("title") or ""), SHORT)


RULE_WORDS = 7   # the short name of a row in words (owner 30.11: about five, enough to know what it is without opening)
_REC = re.compile(r"\s*\((?:recommended|рекомендую|рекомендуется)\)\s*$", re.I)


def _squash(text):
    """A text for a short name: an address as its host, brackets and a leading "да, " dropped."""
    t = re.sub(r"https?://([^/\s:]+(?::\d+)?)\S*", r"\1", text or "")
    t = re.sub(r"\s*\([^)]*\)", "", t)
    return re.sub(r"\s+", " ", re.sub(r"^(?:да|нет|ок|ok)[,.]\s*", "", t.strip(), flags=re.I)).strip()


def _head_words(text, n=RULE_WORDS):
    w = text.split()
    return " ".join(w[:n]).rstrip(" ,.;:—-") + ("…" if len(w) > n else "")


def short_rule(it):
    """A row's name by a rule, without a model: a card with a recommended answer — "<its label>: <the answer>" ("Модели: удалить,
    3,3 ГБ"); a card without one — its question; "waits for your word" — the ask without its address
    and brackets. At most RULE_WORDS words."""
    k = it.get("kind")
    if k == "asked":
        opts = it.get("options") or []
        i = next((j for j, o in enumerate(opts) if _REC.search(o)), -1)
        if i >= 0 and it.get("header"):
            head, rec = it["header"], _REC.sub("", opts[i])
            desc = ((it.get("odesc") or []) + [""] * len(opts))[i]
            if desc and head.lower() in rec.lower():   # the answer only repeats the header ("Restart" · "Нажал «Restart»"): what it brings says more
                rec = first_clause(desc)
            what = re.split(r" — |: ", _squash(rec), maxsplit=1)
            what[0] = what[0][:1].lower() + what[0][1:]
            return f"{head}: " + _head_words(", ".join(what), max(2, RULE_WORDS - len(head.split())))
        return _head_words(_squash(ask_part(it.get("question") or it.get("title"))))
    if k == "wait":   # the ask read from the reply says it best; a bare label of the hub's mark is cleaned as before
        return _head_words(_squash(first_clause(it.get("title") or ""))) if it.get("ask") else _head_words(short_of(it))
    return ""   # the other kinds keep short_of: their object (a tool, a server, a command) is already short


def summary(tool, inp):
    """What a permission asks for, in one line: the command, the file, the address."""
    inp = inp if isinstance(inp, dict) else {}
    for k in ("command", "file_path", "path", "url", "pattern", "description", "prompt"):
        v = inp.get(k)
        if isinstance(v, str) and v.strip():
            return clip(" ".join(v.split()), 200)
    return ""


_TASKREF = re.compile(r"\btask-(\d+)(?:\s*(?:\.\.|…|–)\s*(?:task-)?(\d+))?"
                      r"(?:\s*\((?:[A-Z][A-Z0-9]+-\d+(?:\s*[/,]\s*(?:[A-Z][A-Z0-9]+-)?\d+)*)\))?", re.I)
_KEY = re.compile(r"(?<![(\w-])([A-Z][A-Z0-9]+-\d+)\b(?!\s*\()")
_KEY_IN = re.compile(r"\s*\(([A-Z][A-Z0-9]+-\d+)\)")


def expand_refs(text, titles):
    """Board task numbers and tracker keys as their titles: "task-1..3 (ABC-12/14/20)" → "Dark theme (ABC-12),
    Onboarding (ABC-14), …"; a bare "ABC-33" → "Design review… (ABC-33)". titles — {number: title} of the session's board;
    a number or a key it does not know stays as written."""
    if not titles or not text:
        return text or ""

    def task(m):
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        names = [titles.get(n) for n in range(a, b + 1)] if 0 <= b - a <= 9 else [None]
        return ", ".join(names) if all(names) else m.group(0)

    keys = {}
    for t in titles.values():
        for k in _KEY_IN.findall(t):
            keys[k] = t
    out = _TASKREF.sub(task, text)
    return _KEY.sub(lambda m: keys.get(m.group(1), m.group(1)), out)   # a key inside a title, "(ABC-12)", is left alone


_WANTS = re.compile(r"\b(?:жду|ждём|ждем|выбери|выберите|реши|решите|подтверди|подтвердите|скажи|скажите|ответь|"
                    r"ответьте|дай|дайте|пришли|пришлите|нужен\s+(?:твой|ваш)|нужно\s+(?:твоё|твое|ваше)|"
                    r"waiting\s+for|let\s+me\s+know|pick|choose|confirm)\b", re.I)
_META = re.compile(r"пометк|в\s+списке\s+сессий|hub\s+wait|HANDOFF", re.I)


# the closing line the hub's rule asks of every reply: "Waits for you: <what>" — the session's own words for what it asks
_FOOT = re.compile(r"^(?:waits?\s+for\s+you|ждёт\s+(?:вас|тебя)|ждет\s+(?:вас|тебя)|жду\s+(?:вас|тебя|вашего\s+слова|твоего\s+слова))"
                   r"\s*[:—–-]\s*(.*)$", re.I | re.S)
_NOTHING = re.compile(r"^(?:nothing|none|ничего|нет|—|-|–)\W*$", re.I)


def footer_of(text):
    """The reply's closing "Waits for you: …" line without its label; "" when there is none or it says "nothing"."""
    for p in reversed([plain(p) for p in re.split(r"\n\s*\n", text or "")]):
        m = _FOOT.match(p)
        if m:
            what = m.group(1).strip()
            return "" if not what or _NOTHING.match(what) else what[:1].upper() + what[1:]
    return ""


def ask_of(text):
    """What a reply asks of the owner: its closing "Waits for you: …" line, else the last paragraph with a question,
    else the last one that waits for a word ("Жду, с какой задачи начнём…"); a line about the hub's own "waiting" mark
    does not count."""
    foot = footer_of(text)
    if foot:
        return foot
    paras = [plain(p) for p in re.split(r"\n\s*\n", text or "")]
    paras = [p for p in paras if p and not _META.search(p)]
    asked = [p for p in paras if "?" in _URL.sub(" ", p)] or [p for p in paras if _WANTS.search(p)]
    return asked[-1] if asked else ""


FAV = "⭐"   # the favourite mark: an ordinary owner reaction

# --- the event index ------------------------------------------------------------------------------------------------

class Index:
    """What the core state does not keep: the owner's messages and the reply that answered each one.

    `asks`: {mN: {to, text, ts, seq}} of owner messages still waiting for their turn's result (dropped after a day);
    `turns`: {session: {owners: [mN], files: [...]}} — the open turn of each session;
    `answers`: {mN: {...}} — an owner message, the reply and the files; the newest last."""

    def __init__(self, saved=None):
        self.seq = 0
        self.asks, self.turns, self.answers = {}, {}, {}
        self.said = {}   # {session: {ts, text}} — the last reply of each session (what a "waits for your word" asks)
        self.said_row = {}   # {session: seq of its last session.said}: the row of its last reply in the chat (where "waits for you" is read)
        self.said_seq = 0   # how far `said` is folded: a save without it (an older module) is caught up from the journal tail
        self.favs = {}   # {target: {session, target, quote, ts, seq}} — the owner's ⭐ reactions (the favourites), newest last
        self.unsaid = {}   # {turn.result seq: answer} saved without its feed row (an older module): found again in the tail
        self.turn_at = {}   # {session: [turn.started seq, its session.said seq]} while the tail is read
        if saved:
            self.favs = {f["target"]: f for f in saved.get("favs") or [] if isinstance(f, dict) and f.get("target")}
            self.seq = saved.get("seq") or 0
            self.said = {k: v for k, v in (saved.get("said") or {}).items() if isinstance(v, dict)}
            self.said_seq = saved.get("said_seq") or 0
            self.said_row = {k: v for k, v in (saved.get("said_row") or {}).items() if isinstance(v, int)}
            if "said_row" not in saved:
                self.said_seq = 0   # a save of an older module: `said` is folded again, now with the rows
            self.answers = {a["id"]: a for a in saved.get("answers") or [] if isinstance(a, dict) and a.get("id")}
            for a in self.answers.values():   # the rules may have changed since the save: sort old answers again
                a["report"] = is_report(a.get("body") or "")
                a["question"] = is_question((a.get("q") or "").split(" · ")[0])
            self.unsaid = {a["seq"]: a for a in self.answers.values() if a.get("said") is None and a.get("seq")}

    def saved(self):
        return {"seq": self.seq, "answers": list(self.answers.values()), "said": self.said, "said_row": self.said_row, "said_seq": self.said_seq,
                "favs": list(self.favs.values())}

    def feed(self, ev):
        seq = ev.get("seq") or 0
        kind, data, ent = ev.get("type"), ev.get("data") or {}, ev.get("entity")
        if seq > self.said_seq:
            self.said_seq = seq
            if kind == "session.said" and ent:
                self.said_row[ent] = seq
            text = str(data.get("text") or "").strip() if kind == "turn.result" and ent else ""
            if text and text not in QUIET and not data.get("is_error"):
                self.said[ent] = {"ts": ev.get("ts") or 0, "text": text[:3000]}
        if self.unsaid and ent:   # the row of an answer saved by an older module: its turn's session.said
            if kind == "turn.started":
                self.turn_at[ent] = [seq, None]
            elif kind == "session.said" and ent in self.turn_at:
                self.turn_at[ent][1] = seq
            elif kind == "turn.result":
                a, at = self.unsaid.pop(seq, None), self.turn_at.pop(ent, None)
                if a is not None and at and at[1]:
                    a["said"] = at[1]
        if seq <= self.seq:
            return False
        self.seq = seq
        if kind == "message.received":
            if data.get("owner") and not data.get("action") and data.get("channel") in ("web", "telegram", "cli", "voice"):
                to = data.get("to") or "hub"
                text = str(data.get("text") or "").strip()
                if text and not text.startswith("/"):
                    self.asks[f"m{seq}"] = {"to": to, "text": text[:2000], "ts": ev.get("ts") or 0, "seq": seq}
        elif kind == "turn.started" and ent:
            mark = data.get("marker")
            self.turns[ent] = {"owners": [mark] if mark in self.asks and self.asks[mark]["to"] == ent else [],
                               "files": []}
        elif kind == "message.inject" and ent in self.asks:
            turn = self.turns.get(self.asks[ent]["to"])
            if turn is not None and ent not in turn["owners"]:
                turn["owners"].append(ent)
        elif kind == "session.said" and ent in self.turns:   # the feed's row of the reply: a reaction (⭐) goes on this number
            self.turns[ent]["said"] = seq
        elif kind == "owner.file":
            turn = self.turns.get(data.get("sender") or "")
            if turn is not None and data.get("path"):
                turn["files"].append({"path": data["path"], "caption": str(data.get("caption") or "")[:200]})
        elif kind == "turn.result" and ent:   # turn.stopped comes before the result: the turn ends with the result
            turn = self.turns.pop(ent, None)
            text = str(data.get("text") or "").strip()
            if turn and turn["owners"] and text not in QUIET and not data.get("is_error"):
                first = turn["owners"][0]
                ask = self.asks[first]
                words = " · ".join(self.asks[m]["text"] for m in turn["owners"] if m in self.asks)
                self.answers[first] = {
                    "id": first, "who": ent, "q": words[:2000], "q_ts": ask["ts"], "ts": ev.get("ts") or 0,
                    "seq": seq, "said": turn.get("said"), "body": text[:BODY_MAX], "cut": len(text) > BODY_MAX, "files": turn["files"][:12],
                    "question": is_question(ask["text"]), "report": is_report(text),
                    "title": clip(first_line(text), 80) or clip(plain(ask["text"]), 80)}
            for m in (turn or {}).get("owners") or ():
                self.asks.pop(m, None)
        elif kind == "message.reacted" and data.get("owner") is not False:
            # a favourite is the owner's ⭐ reaction: the core keeps it as the row's badge and tells the session quietly
            # with his next message; another emoji or none on the same row takes the star off
            target = str(data.get("target") or "")
            if target:
                self.favs.pop(target, None)
                if str(data.get("emoji") or "").strip() == FAV:
                    self.favs[target] = {"target": target, "session": str(data.get("session") or ""),
                                         "quote": str(data.get("quote") or "")[:2000], "ts": ev.get("ts") or 0, "seq": seq}
        elif kind == "core.snapshot":   # a rotation carries the state, the index keeps what it has
            pass
        # owner messages that never got a turn of their own (a queue dropped, a session removed) do not pile up
        if len(self.asks) > 200:
            cut = (ev.get("ts") or 0) - DAY
            self.asks = {k: v for k, v in self.asks.items() if v["ts"] >= cut}
        return True

    def trim(self, now):
        cut = now - QUESTION_DAYS * DAY
        keep = sorted((a for a in self.answers.values() if a["ts"] >= cut), key=lambda a: a["seq"])
        self.answers = {a["id"]: a for a in keep[-QUESTIONS_MAX * 3:]}


# --- the marks: the module's own state ------------------------------------------------------------------------------

def marks_of(state):
    """The owner's marks as the core holds them: {"marks": {item id: {d|l, t, w}}, "q": {mN: {s, a}}}."""
    mine = ((state.get("mods") or {}).get(MOD) or {})
    get = lambda k: ((mine.get(k) or {}).get("value") or {}) if isinstance(mine.get(k), dict) else {}
    return {"marks": dict(get("marks")), "q": dict(get("q"))}


def apply_mark(marks, op, item_id, now, until=None, title="", who=""):
    """A new marks dict after the owner's action on an item (done / undone / later / unlater)."""
    out = dict(marks)
    rec = {"t": clip(title or "", 120), "w": who or ""}
    if op == "done":
        out[item_id] = {"d": now, **rec}
    elif op == "later":
        if not isinstance(until, (int, float)) or until <= now:
            raise ValueError("until: a time in the future is needed")
        out[item_id] = {"l": float(until), **rec}
    elif op in ("undone", "unlater"):
        out.pop(item_id, None)
    else:
        raise ValueError(f"unknown action {op}")
    return out


def tickable(item_id):
    return str(item_id).split(":", 1)[0] in TICKABLE


def prune(marks, live_ids, now):
    """Drop marks that cannot matter any more: done ones older than DONE_KEEP, deferred ones of a gone item past their
    time (or LATER_KEEP old). Keeps the module state small (the core limit is 256 KB)."""
    out = {}
    for k, m in marks.items():
        if "d" in m and now - m["d"] < DONE_KEEP:
            out[k] = m
        elif "l" in m and (k in live_ids and now - m["l"] < LATER_KEEP or m["l"] > now):
            out[k] = m
    return out


# --- the views ------------------------------------------------------------------------------------------------------

def _owner_asks(sess, now):
    try:
        from core import owner
        return owner.open_asks(sess, now)
    except Exception:   # noqa: BLE001 — an older core: the state's own list
        return sess.get("asks") or []


def _ask_item(name, req, now):
    rid = req.get("request_id") or req.get("id")
    since = req.get("since") or now
    if req.get("tool") == "AskUserQuestion":
        qs = (req.get("input") or {}).get("questions") or []
        q0 = qs[0] if qs else {}
        opts = [str(o.get("label") or "") for o in q0.get("options") or [] if isinstance(o, dict) and o.get("label")]
        descs = [plain(str(o.get("description") or "")) for o in q0.get("options") or [] if isinstance(o, dict) and o.get("label")]
        looked = any(isinstance(o, dict) and str(o.get("preview") or "").strip() for q in qs for o in q.get("options") or [])
        quick = len(qs) == 1 and not q0.get("multiSelect") and not looked
        title = plain(q0.get("question") or "") or "?"
        heads = []
        for q in qs:   # a form question's own label ("Видео"): what the card is about, said by the session itself
            h = plain(str(q.get("header") or "")) if isinstance(q, dict) else ""
            if h and h not in heads:
                heads.append(h)
        note = plain(" · ".join(q.get("question", "") for q in qs[1:]))
        return {"id": f"q:{name}:{rid}", "kind": "asked", "who": name, "since": since, "title": clip_tail(title, 300),
                "note": clip(note, 300), "request_id": rid, "question": q0.get("question") or "",
                "options": opts[:8] if quick else [], "odesc": descs[:8] if quick else [], "many": len(qs), "card": req.get("id") or "",
                "qs": [str(q.get("question") or "") for q in qs if isinstance(q, dict)][:8], "header": clip(", ".join(heads), 40)}
    return {"id": f"q:{name}:{rid}", "kind": "perm", "who": name, "since": since, "tool": req.get("tool") or "",
            "title": summary(req.get("tool"), req.get("input")) or (req.get("tool") or ""),
            "note": clip(str(req.get("why") or ""), 300), "request_id": rid}


# The core's `waiting` is {text, ts} only: there is no field for whom the session waits for, so the label is the data.
# It is for the owner when a clause of it names him as the one waited for ("выбор владельца", "владелец смотрит") and
# does not say that nothing is waited for from him. Not him: a recipient ("покажу владельцу", "для входа владельца"),
# a thing already done ("владелец закрыл карточки"), a part of a name ("owner-manual-check"); a helper, another
# session, a schedule, CI.
_OWNER = re.compile(r"(?<![\w@-])(?:владел(?:ец|ьца|ьцем|ьце)|owner(?:'s)?|ваш(?:его|е|ей|ему)?|твое?\w*|тебя|вас)(?![\w-])", re.I)
_OWNER_FOR = re.compile(r"\bдля\s+(?:\S+\s+)?(?:владел\w*|owner|вас|тебя)(?![\w-])", re.I)
_OWNER_DID = re.compile(r"(?:владел(?:ец|ьца)|owner)\s+(?:уже\s+)?(?:закрыл|ответил|выбрал|сказал|разрешил|дал|вошёл|вошел|"
                        r"согласовал|подтвердил|closed|answered|chose|said)", re.I)
_NOTHING_FROM = re.compile(r"(?:ничего|не)\s+(?:от\s+\S+\s+)?(?:не\s+)?(?:жд[уё]м?|нужн\w*|надо)|нечего\s+жд", re.I)


def waits_owner(label):
    """Does the session's `hub waiting` label wait for the owner (not a helper, another session or an event)."""
    for c in re.split(r";|\.\s", label or ""):
        c = _OWNER_DID.sub("", _OWNER_FOR.sub("", c))
        if _OWNER.search(c) and not _NOTHING_FROM.search(c):
            return True
    return False


def _wait_item(name, sess, w, index, now, tasks=None):
    """ "Waits for your word": what the session asked for in words. The session's own label ("задачи владельца —
    task-1..3 (ABC-12/14/20)") says little: its task numbers become the backlog titles, and the title is the ask from the
    session's last reply when there is one ("Жду, с какой задачи начнём…"), the label goes below."""
    titles = {}
    if tasks:
        try:
            titles = tasks(sess.get("backlog") or name) or {}
        except Exception:   # noqa: BLE001 — an unreadable board: the label as is
            titles = {}
    label = expand_refs(plain(w["text"]), titles)
    label = label[:1].upper() + label[1:]
    said = (getattr(index, "said", None) or {}).get(name) or {}
    ask = ""
    if said.get("text") and (said.get("ts") or 0) >= (w.get("ts") or now) - 1800:
        ask = expand_refs(ask_of(said["text"]), titles)
    row = (getattr(index, "said_row", None) or {}).get(name)
    if ask:   # the place in the chat where the ask is read: the row of the session's last reply
        return {"id": f"w:{name}:{w.get('ts')}", "kind": "wait", "who": name, "since": w.get("ts") or now,
                "title": clip_tail(ask, 300), "note": clip(label, 300), "row": row, "ask": True, "label": w["text"]}
    return {"id": f"w:{name}:{w.get('ts')}", "kind": "wait", "who": name, "since": w.get("ts") or now,
            "title": clip(label, 300), "note": "", "row": None, "ask": False, "label": w["text"]}


def now_items(state, index, now, tasks=None):
    """Everything that waits for the owner, before marks: [(item)]. tasks(slug) → {task number: title} of a session's
    board, when the caller can read the boards."""
    out = []
    for name, s in (state.get("sessions") or {}).items():
        if s.get("state") == "removed":
            continue
        seen, perm = set(), False
        for req in (s.get("pending") or []) + _owner_asks(s, now):
            rid = req.get("request_id")
            if not rid or rid in seen:
                continue
            seen.add(rid)
            if req.get("tool") != "AskUserQuestion":
                if perm:   # a permission request: only the first open one, one decision at a time
                    continue
                perm = True
            out.append(_ask_item(name, req, now))
        for r in s.get("requests") or []:
            if r.get("state") == "needs-owner":
                out.append({"id": f"t:{name}:{r.get('tool')}", "kind": "tool", "who": name,
                            "since": r.get("since") or now, "tool": r.get("tool") or "",
                            "title": r.get("tool") or "", "note": clip(str(r.get("why") or ""), 300)})
        w = s.get("waiting")
        if w and "stale" not in w and w.get("text"):
            out.append(_wait_item(name, s, w, index, now, tasks))
    carded = {it["who"] for it in out if it["kind"] in ("asked", "perm")}
    for it in out:   # what the chat does not show as a place to answer: the session has a card (that is the item), or its reply has no ask
        if it["kind"] == "wait":
            it["drop"] = ("other" if not waits_owner(it.pop("label")) else "card" if it["who"] in carded
                          else "" if it.get("ask") else "noask")
    for n, per in (state.get("mcp_waits") or {}).items():
        for fp, e in (per or {}).items():
            who = sorted(x["name"] for x in (state.get("sessions") or {}).values()
                         if x.get("state") != "removed" and (n, fp) in ((x.get("mcp_waits") or {}).items()))
            if who:
                out.append({"id": f"m:{n}:{fp}", "kind": "mcp", "who": who[0], "since": e.get("since") or now,
                            "server": n, "fp": fp, "title": n, "note": ", ".join(who[:6]), "sessions": who})
    for p in ((state.get("feeds") or {}).get(FEED) or []):
        text = str(p.get("text") or "").strip()
        if not text:
            continue
        head, _, rest = text.partition("\n")
        by = p.get("by") or ""
        out.append({"id": f"a:{p.get('id')}", "kind": "action", "who": "" if by == "owner" else by,
                    "since": p.get("ts") or now, "title": clip(plain(head), 300), "note": clip(plain(rest), 600)})
    return out


def reviews(state, index, now, open_items=()):
    """Results of the owner's tasks (not questions) the owner has not looked at: "just to look". A result whose session
    has a card or a permission open since that turn is left out: the card already says it (and waits for an answer);
    a report of the hub's move ("Передал…") is left out too."""
    seen = ((state.get("owner") or {}).get("seen") or {})
    asking = {}
    for it in open_items:
        if it["kind"] in ("asked", "perm"):
            asking[it["who"]] = max(asking.get(it["who"], 0), it["since"] or 0)
    names = {n for n, s in (state.get("sessions") or {}).items() if s.get("state") != "removed"}
    cut = now - REVIEW_DAYS * DAY
    out = []
    for a in index.answers.values():
        if a["question"] or a.get("report") or a["ts"] < cut or a["who"] not in names or (seen.get(a["who"]) or 0) >= a["seq"]:
            continue
        if asking.get(a["who"], -1) >= (a.get("q_ts") or a["ts"]):
            continue
        out.append({"id": f"r:{a['id']}", "kind": "review", "who": a["who"], "since": a["ts"], "title": a["title"],
                    "note": clip(plain(a["q"]), 200), "seq": a["seq"], "lead": clip(first_line(a.get("body") or ""), 300)})
    return out


def recap_of(sess):
    """The "working on" line of a session: a dict {text, by, ts} since the core's recap rework, a plain string before."""
    r = sess.get("recap")
    return str(r.get("text") or "") if isinstance(r, dict) else str(r or "")


def progress(state, now):
    """Open tasks at the agents (not on the owner): what each is doing and its step."""
    sessions = state.get("sessions") or {}
    out = []
    for d in (state.get("delegations") or {}).values():
        if d.get("state") != "working":
            continue
        s = sessions.get(d.get("session")) or {}
        if s.get("state") == "removed":
            continue
        ctx = d.get("context") or d.get("words") or ""
        out.append({"id": d.get("id"), "who": d.get("session"), "since": d.get("since") or now,
                    "title": clip(first_line(ctx), 200), "recap": clip(plain(recap_of(s)), 200),
                    "busy": s.get("state") in ("busy", "starting", "dialog")})
    out.sort(key=lambda x: -(x["since"] or 0))
    return out[:30]


def build(state, index, now, todos=None, own=None, tasks=None):
    """The data of both views. todos — {session: TodoWrite steps} when the caller has them; own — the module process's
    copy of its marks ({"marks", "q"}): it knows its own write at once, the folded state a second later."""
    m = own or marks_of(state)
    marks = m["marks"]
    open_now = now_items(state, index, now, tasks)
    raw = open_now + reviews(state, index, now, open_now)
    live = {}
    for it in raw:   # one id is one item: a repeat (the same card in pending and asks) is dropped
        if it["id"] not in live:
            it["short"] = clip(short_rule(it), SHORT) or short_of(it)
            it.pop("lead", None)
            live[it["id"]] = it
    items = list(live.values())
    now_l, review_l, later_l, done_l = [], [], [], []
    for it in items:
        it["back"] = tickable(it["id"])   # "Undo" opens it again; an answer the session got cannot be taken back
        mk = marks.get(it["id"]) or {}
        if "d" in mk and it["back"]:   # a done mark on an open card does not hide it: the session still waits
            done_l.append({**it, "done": mk["d"]})
        elif "l" in mk and mk["l"] > now:
            later_l.append({**it, "until": mk["l"]})
        elif it["kind"] == "review":
            review_l.append(it)
        else:
            now_l.append(it)
    # done items whose source is gone (the card was answered, the post trimmed) still show in "Done" from the mark
    for k, mk in marks.items():
        if "d" in mk and k not in live and now - mk["d"] < DAY:
            done_l.append({"id": k, "kind": KIND_OF.get(k.split(":", 1)[0], "action"), "who": mk.get("w") or "",
                           "title": mk.get("t") or k, "since": mk["d"], "done": mk["d"], "gone": True, "back": tickable(k)})
    now_l.sort(key=lambda x: (ORDER.get(x["kind"], 9), -(x["since"] or 0)))
    review_l.sort(key=lambda x: -(x["since"] or 0))
    later_l.sort(key=lambda x: x["until"])
    done_l = sorted((x for x in done_l if now - x["done"] < DAY), key=lambda x: -x["done"])
    prog = progress(state, now)
    if todos:
        for p in prog:
            steps = todos.get(p["who"]) or []
            if steps:
                p["step"] = sum(1 for x in steps if x.get("status") == "completed")
                p["of"] = len(steps)
    return {"seq": state.get("seq"), "now": now_l, "review": review_l, "later": later_l, "done": done_l,
            "progress": prog, "questions": questions(state, index, m["q"], now), "favs": favs(state, index),
            "counts": {"now": len(now_l), "review": len(review_l), "later": len(later_l)}}


def questions(state, index, qmarks, now):
    """The owner's questions answered by sessions, newest first: the list without the full answer."""
    seen = ((state.get("owner") or {}).get("seen") or {})
    cut = now - QUESTION_DAYS * DAY
    rows = sorted((a for a in index.answers.values() if a["question"] and not a.get("report") and a["ts"] >= cut),
                  key=lambda a: -a["seq"])
    out = []
    for a in rows[:QUESTIONS_MAX]:
        mk = qmarks.get(a["id"]) or {}
        out.append({"id": a["id"], "who": a["who"], "ts": a["ts"], "q_ts": a["q_ts"], "seq": a["seq"],
                    "title": a["title"], "q": clip(plain(a["q"]), 300), "head": clip(plain(a["body"]), 200),
                    "files": len(a["files"]), "unread": (seen.get(a["who"]) or 0) < a["seq"],
                    "star": a.get("said") is not None and str(a["said"]) in index.favs, "said": a.get("said"), "archived": bool(mk.get("a"))})
    return out


def favs(state, index):
    """The favourites, newest first: the owner's ⭐ reactions with the line they were put on (the page sends it along)."""
    names = state.get("sessions") or {}
    out = []
    for f in sorted(index.favs.values(), key=lambda f: -(f["ts"] or 0)):
        mine = f["target"].startswith("m")   # the owner's own message mN; otherwise a session's line (its event number)
        title = clip(first_line(f["quote"]), 80)
        rest = f["quote"].strip().split("\n", 1)   # the preview goes on from where the title ends, not again from the start
        text = plain(rest[1] if len(rest) > 1 and len(first_line(f["quote"])) <= 80 else f["quote"])
        out.append({"target": f["target"], "who": f["session"], "mine": mine, "ts": f["ts"],
                    "title": title or clip(text, 80), "head": clip(text, 300),
                    "gone": bool(f["session"]) and f["session"] not in names})
    return out


def question(index, mid):
    a = index.answers.get(mid)
    return dict(a) if a and a["question"] and not a.get("report") else None


def qmark(qmarks, op, mid, index):
    # gone answers drop their marks; a star used to be the module's own mark ("s") — it is the ⭐ reaction now (the page puts it)
    out = {k: {x: y for x, y in v.items() if x != "s"} for k, v in qmarks.items() if k in index.answers}
    out = {k: v for k, v in out.items() if v}
    rec = out.get(mid) or {}
    if op == "archive":
        rec["a"] = 1
    elif op == "unarchive":
        rec.pop("a", None)
    else:
        raise ValueError(f"unknown action {op}")
    if rec:
        out[mid] = rec
    else:
        out.pop(mid, None)
    return out
