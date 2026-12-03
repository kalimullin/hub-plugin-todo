# To do, Questions and Starred — a module for Hub

Three sections on the hub page with no change to the core: a core module (Module API 2.6, its own process) plus a page
plugin (Plugin API 1.33). The interface speaks Russian and English (by the page language).

- **To do** — a checklist of what waits for the owner: question cards, permissions, tools, MCP sign-ins, "waits for your
  word", "do it by hand" (a session posts `hub post todo "<what>\n<details>"`), results of delegated tasks to look at.
  A tick closes an item; "Undo", "Later", and an answer to a card right from the item.
  Items are grouped by kind: the group title is a verb ("Answer questions", "Connect tools", "Sign in", "Wait for your
  word", "Do by hand", "Look at results"), a row is only the subject (up to 60 characters, the module gives it: `short`,
  and `header` for a form question) and the main button; tools have "Connect all". The name or "…" opens the row: the full
  text, the other answers, "Later", "Delegate", "To chat".
- **In progress** (a tab of To do) — the owner's open tasks: what, who holds it, the status in one line, how long without
  movement. Groups "Waits for you", "In review and merge with developers", "Stuck" and a folded "Going at agents".
  Sources:
  - the direction boards: tasks In Progress (`<directions>/<slug>/backlog/tasks/*.md`);
  - optionally, a task track — a markdown file another session keeps, tables under `## ` headings, columns found by their
    headers «#», «Что», «У кого», «Следующий шаг», «Движение», «Состояние», «Статус». Set its path in
    `hub.json → todo.track`; with no track the tab lists the boards only. The track and the boards are only read, by
    mtime, at most once in 10 s.

  An opened task offers "Continue in chat" (the session that leads it), "Done" and "Not relevant". A mark hides the task
  at once, gives 5 s to undo, then the module tells whoever keeps the source: the track's keeper
  (`hub.json → todo.track_keeper`, the hub session by default) or the lead of the board's direction.
- **Release block** over the In progress groups — a `## Релиз …` section of the track (a table «Пункт / Готово / Что
  мешает / Следующий шаг» and a list «Решения за тобой»); no section — no block. Each item has "Comment": the hub's input
  opens under it, the comment goes as the owner's word (`channel mod:todo`) to the session
  `hub.json → todo.release_route` names for the item (`{"<item>": "<session>", "*": "<session for the rest>"}`; nothing
  fits or the session is gone — the hub session). One send per click (a repeat is the same key). Sent comments stay under
  the item in the module's state.
- **Questions** — the sessions' answers to the owner's questions, like mail: inbox, starred, archive, "Add more".
  Off switch: `hub.json → todo.questions: false`.
- **Starred** — messages marked with a star. The star sits next to "Reply" on a message (on hover; on a phone always, and
  in the long-press menu). A mark is the owner's ⭐ reaction in the core, so it needs the core module "Reactions".

The owner's marks live in the module's state (`mods.todo.marks`, `mods.todo.q`, `mods.todo.og`, `mods.todo.rc`), stars
are core reactions, answers and the starred list are in the module's data folder.

## Install

```
hub module add https://github.com/kalimullin/hub-plugin-todo
```

or from a local clone:

```
hub.json → "modules": {"paths": [..., "<path to the clone>"], "enabled": [..., "todo"]}
```

Turn it off — take `todo` out of `modules.enabled`.

## Settings

All optional, in `hub.json → "todo"`:

| Key | What | Default |
|---|---|---|
| `track` | path to the markdown task track for "In progress" | none: boards only |
| `track_keeper` | the session told about the owner's marks on track tasks | the hub session |
| `release_route` | `{"<release item>": "<session>", "*": "<session>"}` for release comments | the hub session |
| `questions` | `false` hides "Questions" | on |

After a change — `hub restart mod:todo` and reload the page.

## Tests

The tests import the core: put a checkout of agents-hub-core next to this folder or name it in `HUB_REPO`.

```
HUB_REPO=<core checkout> python3 -m unittest discover -s tests                        # synthetic
TODO_REPLAY=<folder with a copy of journal.jsonl> python3 -m unittest discover -s tests   # + a replay of a journal copy
```

## License

Code — MIT (`LICENSE`). The icons in `web/` are Icons8 Forma Regular (https://icons8.com), listed in `icons8.json`.
