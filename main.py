"""The "To do" and "Questions" module: follows the hub journal, builds the items (todo_items.py) and keeps the owner's
marks in its own state (mods.todo.marks / mods.todo.q).

Endpoints (/api/mod/todo/…):
- GET  /items            — both views: what waits for the owner, deferred, done, at the agents, the question list, and
                           "ongoing" — the owner's open tasks from the track and the direction boards (ongoing.py);
- GET  /q/<mN>           — one answer in full (the question, the reply in markdown, the files);
- POST /mark   {id, op: done|undone|later|unlater, until?, title?, who?}  — the owner's mark on an item;
- POST /qmark  {id, op: archive|unarchive}                                — the owner's mark on an answer (its star is the ⭐ reaction);
- POST /ogmark {key, op: done|stale|undo}    — the owner's mark on an "In progress" task: hidden at once, after the undo
                                               window the track's keeper (a board task — its direction's lead) is told;
- POST /rcomment {item, text, client_id?}    — the owner's comment on an item of the release block: goes to the session
                                               hub.json → todo.release_route names for it (relcomments.py), is kept under the item.
Answers to cards, permissions and tools go from the page straight to the core (/api/answer, /api/permission, /api/tools).
"""
import json
import os
import re
import sys
import threading
import time

sys.path.insert(0, os.environ.get("HUB_REPO") or os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import hubmod, journal, reducer  # noqa: E402

import ongoing  # noqa: E402
import relcomments  # noqa: E402
import todo_items as items  # noqa: E402

TAIL = 128 << 20    # the journal is read from its tail (a rotated journal is smaller); older answers are kept in the module data folder
POLL = 1.0


class Live:
    """The core state (the state file + the journal tail, then folded on the fly) and the event index."""

    def __init__(self, state_dir):
        self.dir = state_dir
        self.path = os.path.join(state_dir, "journal.jsonl")
        self.lock = threading.Lock()
        self.state, self.ino, self.offset = None, None, 0
        self.held, self.held_at = None, 0   # the last line: its verdict (core.rejected) comes with the next one
        self.index = items.Index(self._load_saved())
        self.dirty_at = 0
        self.error = None

    # --- persistence of the question list (the journal tail does not reach older answers after a restart)
    def _saved_path(self):
        return os.path.join(hubmod.data_dir(), "answers.json")

    def _load_saved(self):
        try:
            with open(self._saved_path(), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError, KeyError):
            return None

    def save(self):
        tmp = self._saved_path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.index.saved(), f, ensure_ascii=False)
        os.replace(tmp, self._saved_path())

    # --- reading
    def _start(self):
        """From scratch: the index from the journal tail, the state from the core's state file + tail."""
        ino = journal.identity(self.path)
        with open(self.path, "rb") as f:
            size = f.seek(0, 2)
            start = max(0, size - TAIL)
            f.seek(start)
            chunk = f.read(size - start)
        end = chunk.rfind(b"\n") + 1
        lines = chunk[:end].split(b"\n")
        if start:
            lines = lines[1:]
        for line in lines:
            if line.strip():
                try:
                    self.index.feed(json.loads(line))
                except ValueError:
                    pass
        self.state = journal.load_state(self.dir)
        self.held = None
        self.ino, self.offset = ino, start + end

    def poll(self):
        with self.lock:
            try:
                if self.state is None or journal.identity(self.path) != self.ino:
                    self._start()
                    return True
                with open(self.path, "rb") as f:
                    f.seek(self.offset)
                    chunk = f.read()
                end = chunk.rfind(b"\n") + 1
                if not end:
                    return False
                self.offset += end
                fresh = []
                for line in chunk[:end].split(b"\n"):
                    if line.strip():
                        try:
                            fresh.append(json.loads(line))
                        except ValueError:
                            pass
                for ev in fresh:
                    self.index.feed(ev)
                self._fold(fresh)
                self.error = None
                return bool(fresh)
            except FileNotFoundError:
                return False
            except Exception as e:  # noqa: BLE001 — the reason goes to /items and the module log, the loop goes on
                self.error = f"{type(e).__name__}: {e}"
                print("todo: read failed:", self.error, flush=True)
                self.state = None
                return False

    def _fold(self, fresh, flush=False):
        """Fold new lines into our copy of the state in place. A line's verdict (rejected or not) is the next line, so
        the last one waits for it; flush folds it with a copy (a second has passed, nothing came)."""
        pending = ([self.held] if self.held else []) + [e for e in fresh if e.get("seq", 0) > self.state.get("seq", 0)
                                                         or e.get("type") == "core.rejected"]
        self.held = None
        if not pending:
            return
        if not flush:
            self.held, self.held_at = pending.pop(), time.monotonic()
        try:
            for ev, known in reducer.verdicts(pending + ([self.held] if self.held else [])):
                if ev is self.held:
                    break
                if ev.get("type") == "core.snapshot" and (ev.get("data") or {}).get("state"):
                    self.state = reducer.restore(ev)   # the core's own state at this point (as reducer.fold)
                else:
                    self.state, _, _ = reducer.reduce(self.state, ev, known)
        except Exception:  # noqa: BLE001 — a fold of our copy failed: take the core's state again
            self.state, self.held = journal.load_state(self.dir), None

    def run(self):
        last_save = 0
        while True:
            if self.poll():
                self.dirty_at = self.dirty_at or time.monotonic()
            if self.dirty_at and time.monotonic() - last_save > 30:
                with self.lock:
                    self.index.trim(time.time())
                    try:
                        self.save()
                    except OSError as e:
                        print("todo: save failed:", e, flush=True)
                last_save, self.dirty_at = time.monotonic(), 0
            time.sleep(POLL)

    def view(self, fn):
        self.poll()
        with self.lock:
            if self.held and self.state is not None and time.monotonic() - self.held_at > 1:
                self._fold([], flush=True)
            if self.state is None:
                raise hubmod.HTTPError(503, self.error or "journal is being read")
            return fn(self.state, self.index)


LIVE = Live(os.environ.get("HUB_STATE_DIR") or os.path.expanduser("~/.hub-core"))


_BOARDS = {}   # slug → (mtime of its tasks folder, {number: title})
_TASK_FILE = re.compile(r"^task-(\d+)\b", re.I)


def board_titles(slug):
    """{task number: title} of a direction's board (directions/<slug>/backlog/tasks/task-N - ….md, the `title:` line),
    read again only when the folder changes. No board — {}."""
    try:
        from modules.directions import direction
        base = os.path.join(direction.root(), slug, "backlog", "tasks")
        at = os.stat(base).st_mtime
    except Exception:   # noqa: BLE001 — no directions module, no board: the label stays as the session wrote it
        return {}
    got = _BOARDS.get(slug)
    if got and got[0] == at:
        return got[1]
    titles = {}
    for f in os.listdir(base):
        m = _TASK_FILE.match(f)
        if not m or not f.endswith(".md"):
            continue
        try:
            with open(os.path.join(base, f), encoding="utf-8") as fh:
                head = fh.read(4000)
        except OSError:
            continue
        t = re.search(r"^title:\s*['\"]?(.+?)['\"]?\s*$", head, re.M)
        if t:
            titles[int(m.group(1))] = t.group(1).strip()
    _BOARDS[slug] = (at, titles)
    return titles


def _owner(req):
    if not req.owner:
        raise hubmod.HTTPError(403, "only the owner marks items")
    body = req.json()
    if not isinstance(body, dict) or not isinstance(body.get("id"), str) or not body["id"]:
        raise hubmod.HTTPError(400, "JSON {id, op} is needed")
    return body


def _track_path():
    """The track of the owner's open tasks: TODO_TRACK, or hub.json → todo.track; neither — "" (no track)."""
    if os.environ.get("TODO_TRACK"):
        return os.path.expanduser(os.environ["TODO_TRACK"])
    try:
        got = (hubmod.settings() or {}).get("track")
    except Exception:   # noqa: BLE001 — unreadable settings: the default path
        got = None
    got = got if isinstance(got, str) and got.strip() else ongoing.DEFAULT_TRACK
    return os.path.expanduser(got) if got else ""


def _boards_root():
    try:
        from modules.directions import direction
        return direction.root()
    except Exception:   # noqa: BLE001 — no directions module: no boards
        return os.environ.get("HUB_DIRECTIONS") or os.path.expanduser("~/.hub-core/directions")


TRACK = ongoing.Track(_track_path())
BOARDS = ongoing.Boards(_boards_root())


def _sessions(st):
    return {k for k, s in (st.get("sessions") or {}).items() if s.get("state") != "removed"}


def ongoing_view(st, now, marks=True):
    """The "In progress" tab: the track + the boards, read by mtime outside the journal lock's hot path (cached); the
    owner's marked tasks left out (marks=False — all of them, to find one by its key)."""
    sessions = _sessions(st)
    try:
        got = ongoing.view(TRACK.get(now, sessions), BOARDS.get(), sessions, now,
                           marks=hubmod.state.get("og", {}) if marks else None)
        keeper = _keeper() or _hub(st)
        rows = {k: {f: s.get(f) for f in ("state", "role", "raised_by", "backlog")} for k, s in (st.get("sessions") or {}).items()}
        dels = {k: d.get("session") for k, d in (st.get("delegations") or {}).items() if isinstance(d, dict)}
        for t in got["tasks"]:   # who will be told when the owner marks it (the page names them); the chat to continue in
            t["tell"] = keeper if t["src"]["kind"] == "track" else _lead(st, t["src"].get("slug")) or _hub(st)
            t["chat"] = ongoing.chat_for(t, rows, dels, keeper)
        if got.get("release"):
            got = {**got, "release": release_view(got["release"], sessions, now, _hub(st))}
        return got
    except Exception as e:   # noqa: BLE001 — a bug in the tab must not take "To do" down: the tab shows the error
        return {"tasks": [], "counts": {}, "total": 0, "tracked": 0, "error": f"{type(e).__name__}: {e}", "path": TRACK.path}


RC_LOCK = threading.Lock()   # the comments' state: a send and the pruning by the page's reads, one at a time


def _route_table():
    try:
        return (hubmod.settings() or {}).get("release_route")
    except Exception:   # noqa: BLE001 — unreadable settings: every item goes to the default
        return None


def release_view(release, sessions, now, hub="hub"):
    """The release block for the page: each row with the session its comments go to and the comments under it; comments of
    the items the track no longer has are forgotten after a while."""
    with RC_LOCK:
        rc = hubmod.state.get("rc", {})
        rc, changed = relcomments.prune(rc, {r["item"] for r in release["rows"]}, now)
        if changed:
            hubmod.state.set("rc", rc)
    return relcomments.decorate(release, rc, _route_table(), sessions, hub)


@hubmod.route("/flags")
def get_flags(req):
    """What the page may show: "Questions" (the ☰ item and the row of the list) is on unless hub.json → todo.questions is false."""
    try:
        on = (hubmod.settings() or {}).get("questions") is not False
    except Exception:   # noqa: BLE001 — unreadable settings: as if not set
        on = True
    return {"questions": on}


@hubmod.route("/items")
def get_items(req):
    now = time.time()
    own = {"marks": hubmod.state.get("marks", {}), "q": hubmod.state.get("q", {})}

    def go(st, idx):
        got = items.build(st, idx, now, own=own, tasks=board_titles)
        got["ongoing"] = ongoing_view(st, now)
        return got
    return LIVE.view(go)


@hubmod.route("/q/<mid>")
def get_question(req):
    got = LIVE.view(lambda st, idx: items.question(idx, req.params["mid"]))
    if not got:
        raise hubmod.HTTPError(404, "no such answer")
    return got


@hubmod.route("/mark", methods=["POST"])
def mark(req):
    body = _owner(req)
    now = time.time()

    def go(st, idx):
        live = {it["id"] for it in items.now_items(st, idx, now) + items.reviews(st, idx, now)}
        marks = items.apply_mark(hubmod.state.get("marks", {}), body.get("op"), body["id"], now,
                                 until=body.get("until"), title=str(body.get("title") or ""),
                                 who=str(body.get("who") or ""))
        return items.prune(marks, live | {body["id"]}, now)
    try:
        marks = LIVE.view(go)
        hubmod.state.set("marks", marks)
    except ValueError as e:
        raise hubmod.HTTPError(400, str(e)) from None
    return {"ok": True}


@hubmod.route("/qmark", methods=["POST"])
def qmark(req):
    body = _owner(req)
    try:
        q = LIVE.view(lambda st, idx: items.qmark(hubmod.state.get("q", {}), body.get("op"), body["id"], idx))
        hubmod.state.set("q", q)
    except ValueError as e:
        raise hubmod.HTTPError(400, str(e)) from None
    return {"ok": True}


# --- "In progress": the owner's marks "done" / "not relevant" ------------------------------------------------------------

OG_LOCK = threading.Lock()   # the routes and the sender change the marks: one at a time
RETRY = 300                  # a message the core rejected goes again in 5 min


def _hub(st):
    """The hub session's name (kind "hub"), whatever this hub calls it; none — "hub", which the core reads as it."""
    return next((n for n, s in (st.get("sessions") or {}).items() if s.get("kind") == "hub" and s.get("state") != "removed"),
                "hub")


def _lead(st, slug):
    """The session leading the direction slug (its backlog), or ""."""
    for name, s in (st.get("sessions") or {}).items():
        if s.get("backlog") == slug and s.get("state") != "removed":
            return name
    return ""


@hubmod.route("/ogmark", methods=["POST"])
def ogmark(req):
    if not req.owner:
        raise hubmod.HTTPError(403, "only the owner marks tasks")
    body = req.json()
    key, op = (body or {}).get("key") if isinstance(body, dict) else None, (body or {}).get("op") if isinstance(body, dict) else None
    if not isinstance(key, str) or not key or op not in ("done", "stale", "undo"):
        raise hubmod.HTTPError(400, "JSON {key, op: done|stale|undo} is needed")
    now = time.time()

    def find(st, idx):
        task = next((t for t in ongoing_view(st, now, marks=False)["tasks"] if t["key"] == key), None)
        lead = _lead(st, task["src"].get("slug")) if task and task["src"].get("kind") == "board" else ""
        return task, lead
    task, lead = LIVE.view(find) if op != "undo" else (None, "")
    with OG_LOCK:
        try:
            marks = ongoing.apply_mark(hubmod.state.get("og", {}), op, key, task, now, lead)
        except ongoing.Sent:
            raise hubmod.HTTPError(409, "уже передано: чтобы вернуть задачу, напиши об этом в чате, который ведёт трек") from None
        except LookupError:
            raise hubmod.HTTPError(404, "такой задачи уже нет в работе") from None
        except ValueError as e:
            raise hubmod.HTTPError(400, str(e)) from None
        hubmod.state.set("og", marks)
    return {"ok": True}


@hubmod.route("/rcomment", methods=["POST"])
def rcomment(req):
    """The owner's comment on a release item: the owner's own words (channel mod:todo, owner) to the item's session, once —
    the core's repeat key is the page's id of the send, so a second click or a retry of a send that was not answered is not
    a second message. Only a message the core took is kept under the item."""
    if not req.owner:
        raise hubmod.HTTPError(403, "only the owner comments")
    body = req.json()
    body = body if isinstance(body, dict) else {}
    item, text = body.get("item"), body.get("text")
    if not isinstance(item, str) or not item or not isinstance(text, str):
        raise hubmod.HTTPError(400, "JSON {item, text} is needed")
    text = text.strip()
    if not text:
        raise hubmod.HTTPError(400, "пустой комментарий не отправляется")
    if len(text) > relcomments.MAX_TEXT:
        raise hubmod.HTTPError(400, f"комментарий длиннее {relcomments.MAX_TEXT} знаков: сократи его")
    now = time.time()

    def find(st, idx):
        rel = ongoing_view(st, now).get("release") or {}
        return next((r for r in rel.get("rows") or [] if r["item"] == item), None), _sessions(st)
    row, sessions = LIVE.view(find)
    if row is None:
        raise hubmod.HTTPError(404, "такого пункта уже нет в релизе")
    to = row["to"]
    if to not in sessions:
        raise hubmod.HTTPError(409, f"сессии {to} нет: комментарий некому передать: поправь hub.json → todo.release_route")
    with RC_LOCK:
        rc = hubmod.state.get("rc", {})
        dup = relcomments.recent(rc, item, text, now)
        if dup:
            return {"ok": True, "comment": dup}
        seq, why = hubmod.owner(req, "message.received", data={"to": to, "text": relcomments.message(row, text), "wake": True},
                                dedup_key=relcomments.dedup_key(item, text, body.get("client_id"), now), wait=15)
        if seq is None:
            raise hubmod.HTTPError(504, "хаб не ответил за 15 секунд: текст остался в поле, повтори отправку")
        if why is not None and getattr(why, "code", None) != "duplicate":
            raise hubmod.HTTPError(409, str(why))
        comment = {"id": f"rc{seq}", "text": text, "at": now, "to": to}
        hubmod.state.set("rc", relcomments.add(rc, item, comment))
    return {"ok": True, "comment": comment}


def _keeper():
    try:
        return (hubmod.settings() or {}).get("track_keeper") or ""
    except Exception:   # noqa: BLE001 — unreadable settings: the default keeper (the hub)
        return ""


def _send(key, m):
    """The message about one mark, once: the dedup key makes a repeat (a restart mid-send) a refusal, not a second one.
    True — gone (or gone before), False — not now."""
    to, text = ongoing.message(m, TRACK.path, _keeper() or ongoing.TRACK_KEEPER)
    seq, why = hubmod.fact("message.received", {"to": to, "text": text},
                           dedup_key=f"og:{key}:{int(m['at'])}", wait=15)
    if seq is not None and (why is None or getattr(why, "code", None) == "duplicate"):
        return True
    print(f"todo: the message about {key} to {to} did not go: {why or 'the core did not record it'}", flush=True)
    return False


def og_tick(now):
    """One pass of the sender: the marks past their undo window go out (the message is sent outside the lock: a click
    does not wait for it; a mark being sent cannot be undone); the marks whose task left its source are dropped."""
    with OG_LOCK:
        marks = hubmod.state.get("og", {})
        if not marks:
            return
        out = ongoing.due(marks, now)
        for key in out:
            marks[key] = {**marks[key], "sent": "sending"}
        if out:
            hubmod.state.set("og", marks)
    went = {key: _send(key, marks[key]) for key in out}
    try:
        def look(st, idx):
            return TRACK.get(now, _sessions(st)), BOARDS.get(), set(BOARDS.dirs)
        track, boards, slugs = LIVE.view(look)
    except hubmod.HTTPError:
        track = None
    with OG_LOCK:
        marks, changed = hubmod.state.get("og", {}), bool(went)
        for key, ok in went.items():
            if key in marks:
                marks[key] = {**marks[key], **({"sent": now} if ok else {"sent": None, "retry": now + RETRY})}
        if track is not None:
            for key in ongoing.gone(marks, track, boards, slugs):
                if marks[key].get("sent") != "sending":
                    marks.pop(key)
                    changed = True
        if changed:
            hubmod.state.set("og", marks)


def og_run():
    with OG_LOCK:   # a pass cut mid-send (a restart): send again — the dedup key keeps it one message
        marks = hubmod.state.get("og", {})
        if any(m.get("sent") == "sending" for m in marks.values()):
            hubmod.state.set("og", {k: {**m, "sent": None} if m.get("sent") == "sending" else m for k, m in marks.items()})
    while True:
        try:
            og_tick(time.time())
        except Exception as e:  # noqa: BLE001 — the loop goes on; the reason goes to the module log
            print("todo: marks pass failed:", type(e).__name__, e, flush=True)
        time.sleep(1)


@hubmod.hook("doctor")
def doctor(req):
    ok = LIVE.state is not None and not LIVE.error
    return [{"name": "todo", "ok": ok, "detail": LIVE.error or f"answers: {len(LIVE.index.answers)}"}]


if __name__ == "__main__":
    threading.Thread(target=LIVE.run, daemon=True).start()
    threading.Thread(target=og_run, daemon=True).start()
    hubmod.run()
