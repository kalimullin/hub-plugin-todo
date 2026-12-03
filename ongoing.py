"""The "In progress" tab of "To do": the owner's open tasks — what, who holds it, the state in one line, what holds it.

Sources, read only:
- the track: a markdown file another session keeps (`## <table name>` and a table under it; the columns are found by their
  headers: "#", "Что", "У кого", "Следующий шаг", "Движение", and, when the track has them, "Состояние" and "Статус");
- the direction boards (`<directions>/<slug>/backlog/tasks/*.md`, status In Progress) — the agents' own work that is not in
  the track.

Pure parsing (`parse_track`, `board_task`, `view`) plus two small readers that look at the disk by mtime, at most once in
`EVERY` seconds. No track set (hub.json → todo.track) — only the boards; a track that is set but missing or cannot be
parsed is an error the page shows, not an empty list.

The owner's marks "done" / "not relevant" (the "marks" part below): the module hides a marked task at once, and after
the undo window (`HOLD`) tells whoever keeps its source — the track's keeper, or the lead of the direction a board task is
from — to close it. A mark is keyed by the task's tracker keys and its title, not by the track's row: the rows move.
"""
import datetime
import hashlib
import os
import re
import time

DEFAULT_TRACK = ""   # no track by default: hub.json → todo.track names the file
EVERY = 10          # seconds between two looks at the disk
STATUS_MAX = 60     # the one-line status
NEXT_MAX = 60       # the owner's next step
FULL_MAX = 6000     # the opened row: the step in full
GROUPS = ("you", "devs", "stuck", "agents")

_COLS = {"#": "n", "№": "n", "что": "what", "у кого": "who", "следующий шаг": "step", "шаг": "step",
         "движение": "moved", "состояние": "state", "статус": "status"}
_KEY_RUN = re.compile(r"^\s*([A-Z][A-Z0-9]+-\d+(?:\s*(?:,|/|–|-)\s*(?:[A-Z][A-Z0-9]+-)?\d+)*)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_MD = re.compile(r"\*\*|__|`")
_PARENS = re.compile(r"\s*\([^()]*\)")
_DATE = re.compile(r"\b(\d{1,2})\.(\d{1,2})(?:\.(\d{2,4}))?\b")
_UPDATED = re.compile(r"Обновлено:\s*([0-9.]+(?:\s+[0-9:]+)?)", re.I)
_OWNER_STEP = re.compile(r"(?:^|(?<=[.!?;])\s+)Владел(?:ец|ьцу):\s*(.+?)(?=[.!?;](?:\s|$)|$)", re.S)
_REVIEW = re.compile(r"(?<!\w)(?:MR|PR|QA|ревью|мерж|мёрж|review|merge)|!\d+", re.I)
_STUCK = re.compile(r"(?<!\w)(?:отложен[оа]?|жд[её]т|ждём|ждем|стоит|на паузе)(?!\w)", re.I)
_PRODUCT = re.compile(r"[A-Z0-9][A-Za-z0-9+.&-]*(?: [A-Z0-9][A-Za-z0-9+.&-]*){0,2}")
_SESSION = re.compile(r"[a-z0-9][a-z0-9_-]+")
_WORD = re.compile(r"[0-9a-zа-яё]+", re.I)
_STOP = {"для", "в", "и", "на", "с", "по", "к", "из", "от", "до", "the", "a", "of", "in", "to", "срез", "кандидат"}
OWNER_WORDS = {"владелец", "ты", "owner", "you"}
NONE_WORDS = {"", "—", "-", "–", "нет", "никто", "none"}


class TrackError(Exception):
    """The track cannot be used: the text says why, the page shows it."""


def plain(text):
    return re.sub(r"\s+", " ", _MD.sub("", text or "")).strip()


def clip(text, n):
    """Cut by words to n, with "…"; the last punctuation before the cut goes."""
    t = re.sub(r"\s+", " ", text or "").strip()
    if len(t) <= n:
        return t
    cut = t[:n]
    sp = cut.rfind(" ")
    if sp > n * 0.6:
        cut = cut[:sp]
    return cut.rstrip(" ,;:—–-(") + "…"


def first_phrase(text):
    """The first phrase of a step: up to the first sentence end (a dot in a file name or a date does not end it)."""
    t = plain(text)
    m = re.search(r"[.!?;](?=\s|$)", t)
    return t[:m.start()] if m else t


def cap(text):
    return text[:1].upper() + text[1:] if text else text


def norm(text):
    return (text or "").strip().lower().replace("ё", "е")


# --- the track ---------------------------------------------------------------------------------------------------------

def _cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip().replace("\0", "|") for c in s.replace("\\|", "\0").split("|")]


def _is_sep(cells):
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c)


def tables(text):
    """[(section name, [{column: cell}])] of every markdown table under a `## ` heading, columns by their headers."""
    out, section, lines, i = [], "", text.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            section = line[3:].strip()
        elif line.lstrip().startswith("|") and i + 1 < len(lines) and _is_sep(_cells(lines[i + 1])):
            head = [_COLS.get(norm(c).rstrip(":"), "") for c in _cells(line)]
            rows, i = [], i + 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                c = _cells(lines[i])
                rows.append({h: (c[k] if k < len(c) else "") for k, h in enumerate(head) if h})
                i += 1
            out.append((section, head, rows))
            continue
        i += 1
    return out


def state_of(cell):
    """The group of the track's "Состояние" cell; an unknown word — None (the fallback rule decides)."""
    s = norm(cell)
    if not s:
        return None
    if "владел" in s or s.startswith("жд") and ("тебя" in s or "вас" in s):
        return "you"
    if "ревью" in s or "мерж" in s or "review" in s or "merge" in s:
        return "devs"
    if s.startswith("сто") or "отлож" in s or "пауз" in s or "stuck" in s:
        return "stuck"
    if "агент" in s or s.startswith("ид") or "agent" in s:
        return "agents"
    return None


def holders(cell, sessions):
    """The "У кого" cell → its parts: [(text, kind)] with kind owner | session | person | none, in the cell's order."""
    raw = _PARENS.sub("", plain(cell))
    parts = []
    for p in re.split(r"\s*(?:;|,|→|->|\bзатем\b|\bпотом\b)\s*", raw):
        p = p.strip(" .")
        if not p:
            continue
        n = norm(p)
        if n in NONE_WORDS:
            continue
        kind = "owner" if n in OWNER_WORDS else "session" if p in sessions else "person"
        parts.append((p, kind))
    return parts


def title_of(cell):
    """"**Product: what** (KEY-1, note)" → (product, title with the keys). No bold — the text before its first "("."""
    t = cell or ""
    m = _BOLD.search(t)
    if m:
        head, rest = m.group(1).strip(), t[m.end():]
    else:
        p = t.find("(")
        head, rest = (t[:p] if p > 0 else t).strip(), (t[p:] if p > 0 else "")
    head = plain(head)
    product = ""
    if ": " in head:
        a, b = head.split(": ", 1)
        if _PRODUCT.fullmatch(a.strip()) and b:   # a product is a name ("Black Friday"), not a phrase ("Боковая панель каталога")
            product, head = a.strip(), cap(b.strip())
    keys = []
    for par in re.findall(r"\(([^()]*)\)", rest):
        k = _KEY_RUN.match(par)
        if k:
            keys.append(re.sub(r"\s+", " ", k.group(1)).strip())
    if keys and not any(k in head for k in keys):
        head = f"{head} ({'; '.join(keys)})"
    return product, head


def moved_at(cell, now):
    """"04.11" → the local midnight of that day (the year: the latest one not after a month from now); none — None."""
    m = _DATE.search(cell or "")
    if not m:
        return None
    d, mo, y = int(m.group(1)), int(m.group(2)), m.group(3)
    today = datetime.date.fromtimestamp(now)
    try:
        if y:
            year = int(y) + (2000 if len(y) == 2 else 0)
            day = datetime.date(year, mo, d)
        else:
            day = datetime.date(today.year, mo, d)
            if day > today + datetime.timedelta(days=31):
                day = datetime.date(today.year - 1, mo, d)
    except ValueError:
        return None
    return time.mktime(day.timetuple())


def owner_step(step):
    """The owner's part of a step: the phrase after "Владелец:"; none — ""."""
    t = plain(step)
    found = [m.group(1) for m in _OWNER_STEP.finditer(t)]
    if not found:
        return ""
    s = _PARENS.sub("", found[-1]).strip(" «»\"")
    return cap(clip(s, NEXT_MAX))


def fallback_group(section, parts, step):
    """A track without the "Состояние" column: the owner's table → you; a step at a person with MR / review / merge →
    devs; "отложено" / "ждёт" → stuck; the rest is the agents' work."""
    if "владельца" in norm(section) and "без" not in norm(section):
        return "you"
    kinds = {k for _, k in parts}
    if kinds == {"owner"}:
        return "you"
    if "person" in kinds and _REVIEW.search(plain(step)):
        return "devs"
    if not parts or _STUCK.search(plain(step)):
        return "stuck"
    return "agents"


def parse_track(text, now, sessions=()):
    """The track's text → {"tasks", "format": columns | fallback, "updated"}; no table with a "Что" column → TrackError.
    Tables with no rows are an empty list: nothing is in progress."""
    if not (text or "").strip():
        raise TrackError("трек пуст")
    sessions = set(sessions)
    found = [(s, h, rows) for s, h, rows in tables(text) if "what" in h]
    if not found:
        raise TrackError("в треке нет таблицы с колонкой «Что»")
    cols = all("state" in h for _, h, _ in found)
    tasks, seen = [], set()
    for section, head, rows in found:
        for k, r in enumerate(rows):
            what = r.get("what", "")
            if not plain(what):
                continue
            n = plain(r.get("n", "")) or f"{section}:{k + 1}"
            tid = "track:" + n
            if tid in seen:
                tid = f"track:{n}:{k + 1}"
            seen.add(tid)
            product, title = title_of(what)
            parts = holders(r.get("who", ""), sessions)
            step = r.get("step", "")
            group = state_of(r.get("state", "")) or fallback_group(section, parts, step)
            status = plain(r.get("status", "")) or first_phrase(step)
            if group == "devs":   # the reviewer: the last person in the cell ("QA, затем Олег" → Олег)
                people = [p for p in parts if p[1] == "person"]
                hold = people[-1] if people else (parts[0] if parts else ("", "none"))
            else:
                hold = parts[0] if parts else ("", "none")
            session = next((p for p, kd in parts if kd == "session"), "")
            tasks.append({
                "id": tid, "n": plain(r.get("n", "")), "product": product, "title": clip(title, 120),
                "holder": hold[0], "holder_kind": hold[1], "session": session, "group": group,
                "status": clip(status, STATUS_MAX), "next": owner_step(step) if group == "you" else "",
                "step": clip(plain(step), FULL_MAX), "about": plain(what), "moved": moved_at(r.get("moved", ""), now),
                "src": {"kind": "track", "table": section, "n": plain(r.get("n", ""))},
            })
    up = _UPDATED.search(text[:2000])
    got = {"tasks": tasks, "format": "columns" if cols else "fallback", "updated": up.group(1) if up else ""}
    rel = parse_release(text)
    if rel:
        got["release"] = rel
    return got


# --- the release block ---------------------------------------------------------------------------------------------------

REL_COLS = {"пункт": "item", "готово": "done", "что мешает": "block", "следующий шаг": "step"}
REL_MAX = 400       # one cell of the release table
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*\S)")


def _text(cell):
    """A cell as plain text: a link is its words, bold and code are bare, no line breaks."""
    return clip(plain(_LINK.sub(r"\1", cell or "")), REL_MAX)


def parse_release(text):
    """The `## Релиз …` section of the track → {"title", "updated", "rows", "decisions"}, or None when the track has none
    (or its table has no "Пункт" and "Следующий шаг" columns or no rows): the page then shows no block. The table's columns
    are found by their headers; the line "Решения за тобой:" under it is followed by a list."""
    lines = (text or "").splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"##\s+Релиз(?:\s|$)", l)), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    body = lines[start + 1:end]
    rel = {"title": plain(lines[start][3:]), "updated": "", "rows": [], "decisions": []}
    up = next(filter(None, (_UPDATED.search(l) for l in body if not l.lstrip().startswith("|"))), None)
    rel["updated"] = up.group(1).strip() if up else ""
    for k, line in enumerate(body):
        if not (line.lstrip().startswith("|") and k + 1 < len(body) and _is_sep(_cells(body[k + 1]))):
            continue
        head = [REL_COLS.get(norm(c).rstrip(":"), "") for c in _cells(line)]
        if "item" not in head or "step" not in head:
            return None
        for r in body[k + 2:]:
            if not r.lstrip().startswith("|"):
                break
            c = _cells(r)
            row = {h: _text(c[j]) if j < len(c) else "" for j, h in enumerate(head) if h}
            if row.get("item"):
                rel["rows"].append({f: row.get(f, "") for f in REL_COLS.values()})
        break
    if not rel["rows"]:
        return None
    mark = next((k for k, l in enumerate(body) if norm(plain(l)).startswith("решени")), None)
    if mark is not None:
        for line in body[mark + 1:]:
            b = _BULLET.match(line)
            if b:   # the list's own ";" and "." between items are not words
                rel["decisions"].append(_text(b.group(1)).rstrip(";,. "))
            elif line.strip() and rel["decisions"]:
                break
    return rel


# --- the direction boards ----------------------------------------------------------------------------------------------

def _front(text):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    meta = {}
    for line in text[3:end].splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip("'\"")
    return meta, text[end + 4:]


def board_task(slug, text):
    """A board task file → its item when it is In Progress, otherwise None."""
    meta, body = _front(text)
    if norm(meta.get("status")) != "in progress" or not meta.get("title"):
        return None
    desc = ""
    m = re.search(r"^## Description\s*\n(.*?)(?=^## |\Z)", body, re.M | re.S)
    if m:
        desc = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip()
    up = None
    d = re.match(r"(\d{4})-(\d\d)-(\d\d)(?:\s+(\d\d):(\d\d))?", meta.get("updated_date") or meta.get("created_date") or "")
    if d:
        up = time.mktime(datetime.datetime(*(int(x) for x in d.groups() if x is not None)).timetuple())
    return {"slug": slug, "task": meta.get("id") or "", "title": meta["title"], "desc": desc, "updated": up}


def _words(text):
    return {w for w in (x.lower().replace("ё", "е") for x in _WORD.findall(text or "")) if len(w) > 1 and w not in _STOP}


_KEY = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")


def covered(b, tasks):
    """Is a board task already a row of the track: a common tracker key; or the same session and either three common
    words or every word of the row's title in the board's ("UI v2" in "UI v2 в коде платформы"). Two common words alone
    are not enough: "App Store" is in the launch and in its screenshots. A doubt shows the board task: a repeat is
    better than a task hidden."""
    keys = set(_KEY.findall(b["title"])) - {b["task"]}
    bw = _words(b["title"])
    for t in tasks:
        if keys & set(_KEY.findall(t["about"] + " " + t["step"])):
            return True
        if b["slug"] in (t["session"], t["holder"]) or b["slug"] in _SESSION.findall(t["about"]):
            tw = _words(_KEY.sub("", _PARENS.sub("", t["title"])))
            common = bw & _words(t["about"])
            if len(common) >= 3 or (len(tw) >= 2 and tw <= bw):
                return True
    return False


def board_items(boards, tasks, sessions=()):
    out = []
    for b in boards:
        if covered(b, tasks):
            continue
        title = re.sub(r"^(?:Срез|Кандидат|Slice)(?:\s*\d+)?\s*[:.]\s*", "", b["title"]).strip()
        desc = plain(b["desc"])
        out.append({
            "id": f"board:{b['slug']}:{b['task']}", "n": "", "product": "", "title": clip(cap(title), 120),
            "holder": b["slug"], "holder_kind": "session" if b["slug"] in sessions else "direction",
            "session": b["slug"] if b["slug"] in sessions else "", "group": "agents",
            "status": clip(first_phrase(desc), STATUS_MAX) if desc else "", "next": "",
            "step": clip(desc, FULL_MAX), "about": b["title"], "moved": b["updated"],
            "src": {"kind": "board", "slug": b["slug"], "task": b["task"]},
        })
    return out


def view(track, boards, sessions, now, marks=None):
    """The tab's data: track = {"tasks", "format", "updated", "path"} or {"error", "path"}; boards = [board_task(...)].
    marks — the owner's marks ({key: mark}): a marked task is left out (a board task the track covers stays covered)."""
    sessions = set(sessions)
    tasks = [dict(t) for t in (track.get("tasks") or [])]
    for t in tasks:   # a session named in the track may be gone or new since the parse: name it as the page sees it
        if t["holder_kind"] in ("session", "person") and t["holder"]:
            t["holder_kind"] = "session" if t["holder"] in sessions else "person"
    tasks += board_items(boards, tasks, sessions)
    for t in tasks:
        t["key"] = task_key(t)
    if marks:
        tasks = [t for t in tasks if not marked(marks, t)]
    order = {g: k for k, g in enumerate(GROUPS)}
    # the oldest first (the longest without movement), the devs by person; the agents' work — the freshest first
    tasks.sort(key=lambda t: (order[t["group"]], t["holder"].lower() if t["group"] == "devs" else "",
                              (-1 if t["group"] == "agents" else 1) * (t["moved"] if t["moved"] is not None else now)))
    counts = {g: sum(1 for t in tasks if t["group"] == g) for g in GROUPS}
    tracked = sum(1 for t in tasks if t["src"]["kind"] == "track")
    return {"tasks": tasks, "counts": counts, "total": len(tasks), "tracked": tracked, "error": track.get("error") or "",
            "format": track.get("format") or "", "updated": track.get("updated") or "", "path": track.get("path") or "",
            **({"release": track["release"]} if track.get("release") else {})}


# --- the owner's marks: "done" / "not relevant" ------------------------------------------------------------------------

HOLD = 8            # seconds from the mark to the message: the page offers "Undo" for 5 s, the rest is the network's slack
OPS = {"done": "Готово", "stale": "Неактуально"}
TRACK_KEEPER = "hub"   # the hub session (the core reads "hub" as it); hub.json → todo.track_keeper overrides it
_TITLE_KEYS = re.compile(r"\s*\((?:[A-Z][A-Z0-9]+-\d+[^()]*)\)")


def _ident(t):
    """(tracker keys, title words) of a task: what stays when the track is rewritten (its rows move, holders change)."""
    if t["src"].get("kind") == "board":
        return (f"{t['src'].get('slug')}:{t['src'].get('task')}",), ()
    keys = tuple(sorted(set(_KEY.findall(t.get("about") or t.get("title") or ""))))
    words = tuple(sorted(_words(_TITLE_KEYS.sub("", t.get("title") or ""))))
    return keys, words


def task_key(t):
    """The task's mark key: "board:<slug>:<task>", or "track:" + a hash of its tracker keys and title words."""
    if t["src"].get("kind") == "board":
        return f"board:{t['src'].get('slug')}:{t['src'].get('task')}"
    keys, words = _ident(t)
    return "track:" + hashlib.sha1(("|".join(keys) + "#" + " ".join(words)).encode()).hexdigest()[:16]


def marked(marks, t):
    """Is the task under one of the marks: the same key, or (a track task rewritten since) the same tracker keys, or
    the same title words."""
    key = t.get("key") or task_key(t)
    if key in marks:
        return True
    if t["src"].get("kind") == "board":
        return False
    keys, words = _ident(t)
    for m in marks.values():
        if m.get("kind") != "track":
            continue
        if keys and tuple(m.get("keys") or ()) == keys or words and tuple(m.get("words") or ()) == words:
            return True
    return False


def new_mark(t, op, now, lead=""):
    """The mark the module keeps: enough to name the task in the message after the track has moved on."""
    if op not in OPS:
        raise ValueError(f"op is one of {', '.join(OPS)}")
    keys, words = _ident(t)
    src = t.get("src") or {}
    return {"op": op, "at": now, "sent": None, "kind": src.get("kind") or "track", "title": t.get("title") or "",
            "n": src.get("n") or "", "table": src.get("table") or "", "slug": src.get("slug") or "",
            "task": src.get("task") or "", "lead": lead, "keys": list(keys), "words": list(words)}


class Sent(Exception):
    """An undo after the message went: the keeper already has it."""


def apply_mark(marks, op, key, task, now, lead=""):
    """The owner's mark → the new marks. done / stale on a marked task changes nothing (a double click, a second tab:
    one mark, one message); undo drops a mark whose message has not gone yet, after it — Sent."""
    marks = dict(marks or {})
    if op == "undo":
        m = marks.get(key)
        if m and m.get("sent"):
            raise Sent(key)
        marks.pop(key, None)
        return marks
    if op not in OPS:
        raise ValueError(f"op is one of {', '.join(OPS)}, undo")
    if key in marks:
        return marks
    if task is None:
        raise LookupError(key)
    marks[key] = new_mark(task, op, now, lead)
    return marks


def due(marks, now, hold=HOLD):
    """Keys of the marks whose undo window is over and whose message has not gone (or failed and may go again)."""
    return [k for k, m in marks.items() if not m.get("sent") and now - m["at"] >= hold and now >= (m.get("retry") or 0)]


_DELEG = re.compile(r"(?<![\w-])(d\d{4,})(?![\w-])")
CLOSED = ("retired", "removed")


def chat_for(t, sessions, delegations, keeper=TRACK_KEEPER):
    """The chat "Continue in chat" opens: the session that leads the task — the session in "У кого", else the one a
    task number dN in the row was given to, else a session the row names; a closed one (retired, removed) gives its
    direction's lead. None of them — the direction of the row's product or board; else the track's keeper.
    sessions — {name: {state, role, raised_by, backlog}}, delegations — {dN: session}."""
    alive = lambda n: bool(n) and n in sessions and sessions[n].get("state") not in CLOSED   # noqa: E731
    leads = {s.get("backlog"): n for n, s in sessions.items() if s.get("backlog") and alive(n)}

    def direction(n):
        s = sessions.get(n) or {}
        slug = s.get("backlog") or ((sessions.get(s.get("raised_by")) or {}).get("backlog") if s.get("role") == "executor" else None)
        return leads.get(slug)
    text = f"{t.get('about') or ''} {t.get('step') or ''}"
    cands = [t.get("session"), t.get("holder") if t.get("holder_kind") in ("session", "direction") else ""]
    cands += [delegations.get(d) for d in _DELEG.findall(text)]
    cands += [w for w in _SESSION.findall(text) if len(w) >= 3 and w in sessions]
    if (t.get("src") or {}).get("kind") == "board":
        cands.insert(0, leads.get(t["src"].get("slug")))
    for c in cands:
        if not c:
            continue
        if alive(c):
            return c
        if direction(c):
            return direction(c)
    slug = norm(t.get("product")).replace(" ", "-")
    return leads.get(slug) or keeper


def message(m, track_path="", keeper=TRACK_KEEPER):
    """(to whom, text) of the message about a mark: a track task — to the track's keeper; a board task — to the
    direction's lead (none — to the hub)."""
    what = OPS[m["op"]]
    ask = "закрой её" if m["op"] == "done" else "убери её"
    if m["kind"] == "board":
        to = m.get("lead") or "hub"
        where = f"доски направления {m['slug']}" + (f", {m['task']}" if m.get("task") else "")
        text = (f"Владелец отметил задачу {where} «{m['title']}» как «{what}» (Дела → В работе).\n\n"
                f"Просьба: {ask} на доске ({'Done' if m['op'] == 'done' else 'снять с In Progress / в архив'}). "
                "У владельца она уже скрыта.")
        return to, text
    row = f"строка {m['n']}" if m.get("n") else "строка"
    table = f" в таблице «{m['table']}»" if m.get("table") else ""
    path = f" ({track_path})" if track_path else ""
    text = (f"Владелец отметил задачу трека{path} как «{what}» (Дела → В работе): {row}{table} — «{m['title']}».\n\n"
            f"Просьба: {ask} из трека открытых задач"
            + (" (перенеси в сделанное)" if m["op"] == "done" else "") +
            ". У владельца она уже скрыта и не всплывёт, даже пока трек не обновлён.")
    return keeper, text


def gone(marks, track, boards, slugs):
    """Keys of marks whose task is no longer in its source (the track or the board took it off): they can be forgotten.
    A track that did not read gives none of the track's, a board not read (slugs — the boards read) none of its: an error
    is not "the task is gone"."""
    out = []
    tasks = None if track.get("error") else [dict(t) for t in (track.get("tasks") or [])]
    live = {f"board:{b['slug']}:{b['task']}" for b in boards}
    for key, m in marks.items():
        if m.get("kind") == "board":
            if m.get("slug") in slugs and key not in live:
                out.append(key)
        elif tasks is not None and not any(marked({key: m}, t) for t in tasks):
            out.append(key)
    return out


# --- the readers (the disk, by mtime) ----------------------------------------------------------------------------------

class Track:
    """The track file read again only when its mtime or size changed, the disk looked at no more than once in EVERY s.
    No path — no track, no error; a missing or broken track gives {"error"}; sessions change the parse (who is a session), so they are part of the key."""

    def __init__(self, path, every=EVERY, clock=time.monotonic):
        self.path, self.every, self.clock = path, every, clock
        self.looked, self.key, self.got = None, None, None

    def get(self, now, sessions=()):
        t = self.clock()
        if self.got is not None and self.looked is not None and t - self.looked < self.every:
            return self.got
        self.looked = t
        if not self.path:   # no track set: the tab lists the boards' tasks only
            self.key, self.got = None, {"tasks": [], "path": ""}
            return self.got
        sess = tuple(sorted(sessions))
        try:
            st = os.stat(self.path)
        except FileNotFoundError:
            self.key, self.got = None, {"error": f"трек не найден: {self.path}", "path": self.path}
            return self.got
        except OSError as e:
            self.key, self.got = None, {"error": f"трек не читается: {e}", "path": self.path}
            return self.got
        key = (st.st_mtime_ns, st.st_size, sess, datetime.date.fromtimestamp(now))
        if key == self.key and self.got is not None:
            return self.got
        try:
            with open(self.path, encoding="utf-8") as f:
                text = f.read()
            got = parse_track(text, now, sessions)
            got["path"] = self.path
        except UnicodeDecodeError:
            got = {"error": "трек не в UTF-8", "path": self.path}
        except OSError as e:
            got = {"error": f"трек не читается: {e}", "path": self.path}
        except TrackError as e:
            got = {"error": f"трек не разобрать: {e}", "path": self.path}
        self.key, self.got = key, got
        return got


class Boards:
    """In Progress of every direction board; a board's folder is read again only when its mtime changed."""

    def __init__(self, root, every=EVERY, clock=time.monotonic):
        self.root, self.every, self.clock = root, every, clock
        self.looked, self.dirs, self.got = None, {}, []

    def get(self):
        t = self.clock()
        if self.looked is not None and t - self.looked < self.every:
            return self.got
        self.looked = t
        try:
            slugs = sorted(x for x in os.listdir(self.root) if not x.startswith(("_", ".")))
        except OSError:
            self.dirs, self.got = {}, []
            return self.got
        dirs = {}
        for slug in slugs:
            base = os.path.join(self.root, slug, "backlog", "tasks")
            try:
                at = os.stat(base).st_mtime_ns
            except OSError:
                continue
            old = self.dirs.get(slug)
            if old and old[0] == at:
                dirs[slug] = old
                continue
            items = []
            for f in sorted(os.listdir(base)):
                if not f.endswith(".md"):
                    continue
                try:
                    with open(os.path.join(base, f), encoding="utf-8") as fh:
                        b = board_task(slug, fh.read(20000))
                except (OSError, UnicodeDecodeError):
                    continue
                if b:
                    items.append(b)
            dirs[slug] = (at, items)
        self.dirs = dirs
        self.got = [b for _, items in dirs.values() for b in items]
        return self.got
