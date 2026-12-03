"""The owner's comments on the release block's items (Дела → В работе → «Релиз …»): who gets a comment, its text for the
session, and the comments kept under their item. Pure functions; the routes and the sending are in main.py.

A comment is kept by the item's title (the track is rewritten every couple of hours, a row number or a table does not
outlive that): {title: {"c": [{"id", "text", "at", "to"}], "miss": None | when the item was first not found}}. An item
gone from the track hides its comments at once and loses them after GONE_AFTER (a half-written track is not "gone").
"""
import hashlib

DEFAULT_TO = "hub"   # the hub session (the core reads "hub" as it); hub.json → todo.release_route {"*": …} overrides it
MAX_TEXT = 4000
DUP_WINDOW = 30                # s: the same words under the same item again are the same click
GONE_AFTER = 3600
KEEP = 50                      # comments under one item
CLIP = 200                     # one table cell in the message


def route(item, table, sessions, fallback=DEFAULT_TO):
    """The session an item's comments go to: the route table's for the item, else its "*" entry, and when neither names a
    live session (unknown, removed) — the fallback (the hub session)."""
    table = table if isinstance(table, dict) else {}
    for to in (table.get(item), table.get("*")):
        if isinstance(to, str) and to in sessions:
            return to
    return fallback


def _clip(s):
    s = " ".join(str(s or "").split())
    return s if len(s) <= CLIP else s[:CLIP - 1].rstrip() + "…"


def message(row, text):
    """The words that reach the session: the item and where it stands (what the owner saw), then the comment."""
    seen = [f"{k}: {_clip(row.get(f))}" for k, f in (("готово", "done"), ("мешает", "block"), ("дальше", "step")) if _clip(row.get(f))]
    return f"Комментарий владельца к пункту релиза «{row['item']}»" + (f" ({'; '.join(seen)})" if seen else "") + f": {text}"


def dedup_key(item, text, client_id=None, now=0):
    """The core's repeat key: the page's id of this send, and without it the words under the item within a minute."""
    if isinstance(client_id, str) and client_id.strip() and len(client_id) <= 100:
        return "rc:" + client_id.strip()
    return "rc:" + hashlib.sha1(f"{item}\0{text}\0{int(now // 60)}".encode()).hexdigest()[:24]


def recent(rc, item, text, now):
    """The comment with these very words sent under the item a moment ago, or None."""
    for c in reversed((rc.get(item) or {}).get("c") or []):
        if c.get("text") == text and now - c.get("at", 0) < DUP_WINDOW:
            return c
    return None


def add(rc, item, comment):
    """rc with the comment under the item (a new dict: the state is given and taken as a copy)."""
    got = rc.get(item) or {"c": [], "miss": None}
    return {**rc, item: {"c": (got.get("c") or [])[-(KEEP - 1):] + [comment], "miss": None}}


def decorate(release, rc, table, sessions, fallback=DEFAULT_TO):
    """The release with each row's route (`to`) and its comments, oldest first; the track's own dict stays as it was."""
    rows = []
    for r in release.get("rows") or []:
        rows.append({**r, "to": route(r["item"], table, sessions, fallback), "comments": list((rc.get(r["item"]) or {}).get("c") or [])})
    return {**release, "rows": rows}


def prune(rc, titles, now):
    """(rc, changed): the items present lose their `miss`; the ones not found get it, and are dropped GONE_AFTER later."""
    out, changed = {}, False
    for item, got in rc.items():
        if item in titles:
            if got.get("miss") is not None:
                got, changed = {**got, "miss": None}, True
        elif got.get("miss") is None:
            got, changed = {**got, "miss": now}, True
        elif now - got["miss"] > GONE_AFTER:
            changed = True
            continue
        out[item] = got
    return out, changed
