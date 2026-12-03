// "To do" and "Questions": two views of the hub page over the todo module (/api/mod/todo/…).
// To do (a checklist): what waits for the owner — cards, permissions, tools, sign-ins, "waits for your word", "do it by
// hand", results to look at; a tick closes, "Undo", "Later", an answer to a card right from the item.
// Questions (mail): the sessions' answers to the owner's questions — inbox, starred, archive, the answer in full.
const API = "/api/mod/todo";
const TEXT = {
  ru: {
    todo: "Дела", questions: "Вопросы", waits_you: (n) => `${n} ${plural(n, "ждёт", "ждут", "ждут")} тебя`,
    tab_now: "Ждут тебя", tab_later: "Отложенные", tab_done: "Готово",
    sec_now: "Ждут тебя", sec_progress: "У агентов, не на тебе",
    less_review: "Свернуть",
    kind: { asked: "Вопрос", perm: "Разрешение", tool: "Инструмент", mcp: "Вход", wait: "Ждёт слова", action: "Сделать руками", review: "Посмотреть" },
    perm_title: (tool, what) => (what ? `${tool}: ${what}` : `Разрешить ${tool}`),
    tool_title: (tool) => `Подключить инструмент ${tool}`, mcp_title: (s) => `Войти в ${s}`,
    mcp_note: (who) => `Ждут: ${who}`, wait_title: (t) => (t ? t[0].toUpperCase() + t.slice(1) : t),
    answer_words: "Ответить словами", send: "Отправить", allow: "Разрешить", deny: "Отклонить", connect: "Подключить",
    not_needed: "Не нужно", open_chat: "В чат", open_question: "В чат", reply: "Ответить", in_words: "Словами",
    later: "Отложить", do_it: "Поручить", do_it_text: (t) => `Сделай сам, без меня: «${t}»`,
    not_needed_msg: "Не нужно, не жди этого от меня.", ticked_tag: "Отмечено", will_answer: "Отвечу «Не нужно»",
    close: "Закрыть", to_reply: "В чат", tick_done: "Сделано", tick_not_needed: "Не нужно: отвечу сессии «Не нужно»",
    mcp_not_needed: (s) => `Вход в ${s} не нужен, продолжай без него.`, ago: (s) => `${s} назад`,
    mark_done: (t) => `Отметить сделанным: ${t}`, undo: "Вернуть", back_now: "Вернуть сейчас",
    sending: "Отправляю…", sent: "Отправлено", failed: (e) => `Не отправилось: ${e}`, retry: "Повторить",
    later_3h: "Через 3 часа", later_evening: "Вечером, в 19:00", later_morning: "Завтра в 9:00",
    later_monday: "В понедельник в 9:00", later_week: "Через неделю",
    until: (s) => `до ${s}`, done_at: (s) => `сделано ${s}`,
    empty_now: "Ничего не ждёт тебя", empty_now_sub: "Вопросы, разрешения и просьбы сессий появятся здесь сами",
    empty_later: "Отложенного нет", empty_later_sub: "«Отложить» у пункта уберёт его сюда до выбранного времени",
    empty_done: "Сегодня ещё ничего не отмечено", empty_done_sub: "Отмеченные галочкой дела лежат здесь сутки",
    loading: "Собираю дела…", error: "Дела не загрузились", error_sub: (e) => `Причина: ${e}. Обычно помогает «Повторить» через минуту.`,
    unread: (n) => `${n} ${plural(n, "непрочитанный", "непрочитанных", "непрочитанных")}`,
    inbox: "Входящие", starred: "Со звёздочкой", inbox_s: "Входящие", starred_s: "Звёзды",
    tab_now_s: "Сейчас", tab_later_s: "Потом", archive: "Архив", star: "Звёздочка", unstar: "Убрать звёздочку",
    to_archive: "В архив", from_archive: "Из архива", you_asked: (t) => `Твой вопрос${t ? `, ${t}` : ""}`,
    answered: (who, t) => `Ответ: ${who}${t ? `, ${t}` : ""}`, open_thread: "открыть в чате",
    write_more: (who) => `Дописать: уйдёт ${who} новым сообщением`, to_whom: (n, hubToo) => (hubToo ? "Хабу" : `сессии ${n}`),
    empty_inbox: "Входящие пусты", empty_inbox_sub: "Спроси хаб о чём угодно, и ответ придёт сюда письмом",
    empty_starred: "Звёздочек нет", empty_starred_sub: "Отметь важный ответ звёздочкой, чтобы он был под рукой",
    empty_archive: "Архив пуст", empty_archive_sub: "Прочитанное убирай в архив, чтобы входящие оставались короткими",
    fav: "Избранное", fav_add: "В избранное", fav_remove: "Убрать из избранного", fav_n: (n) => `${n} ${plural(n, "сообщение", "сообщения", "сообщений")}`,
    fav_empty: "Здесь пусто", fav_empty_sub: "Отметьте сообщение в чате звёздочкой: оно не потеряется, а сессия узнает, что оно важно",
    row_fav_empty: "Отмеченные звёздочкой сообщения", opt_title: "Дела, Вопросы, Избранное",
    opt_hint: "Строки над чатами в списке слева. В меню ☰ эти разделы есть всегда.",
    opt_todo: "Дела в списке слева", opt_q: "Вопросы в списке слева", opt_fav: "Избранное в списке слева", fav_gone: "чата уже нет", fav_to: (s) => `вы → ${s}`,
    fav_failed: "Звёздочка не поставилась", fav_err: "Избранное не загрузилось",
    fav_lost: "Сообщение не нашлось в истории чата: открыт сам чат", fav_seek: (n) => `Ищу сообщение в истории чата${n ? ` · ${n} с` : "…"}`,
    back: "Назад", row_todo_empty: "Ничего не ждёт тебя", row_q_empty: "Ответы на твои вопросы придут сюда", cut: "Ответ длинный, целиком он в чате", hub: "Хаб", owner: "ты",
    yesterday: "вчера", min: "мин", h: "ч",
    group: { asked: "Ответить на вопросы", perm: "Разрешить", tool: "Подключить инструменты", mcp: "Войти в сервисы",
      wait: "Ждут твоего слова", action: "Сделать руками", review: "Посмотреть итоги" },
    connect_all: "Подключить все", sign_in: "Войти", open: "Открыть", more_n: (n) => `Ещё ${n}`,
    your_task: (t) => `Твоя задача: «${t}»`, mcp_link: "Открыть вход",
    mcp_pending: "Вход начат: ссылка появится в плашке «MCP ждёт входа» вверху страницы", mcp_done: "Вход уже выполнен",
    tab_ongoing: "В работе", tab_ongoing_s: "В работе",
    og: { you: "Ждут тебя", devs: "На ревью и мерже у разработчиков", stuck: "Стоят", agents: "Идут у агентов" },
    og_show: "Показать", og_hide: "Свернуть", og_none: "Без исполнителя", og_you: "ты",
    og_today: "сегодня", og_days: (n) => `${n} д`, og_stale: (n) => `Без движения ${n} ${plural(n, "день", "дня", "дней")}`,
    og_more: (t) => `Подробнее: ${t}`,
    og_op: { done: "Готово", stale: "Неактуально" }, og_undo: "Отменить",
    og_continue: "Продолжить в чате", og_continue_in: (s) => `Продолжить в чате ${s}`, og_chat: (s) => `чат ${s}`,
    og_op_label: (op, t) => `${op === "done" ? "Готово" : "Неактуально"}: ${t}`,
    og_marked: (op) => op === "done" ? "Отмечено: готово" : "Отмечено: неактуально",
    og_will_tell: (s) => `${s} уберёт из трека`, og_will_tell_board: (s) => `${s} закроет на доске`,
    og_told: (s) => `Передано ${s}`, og_mark_failed: (e) => `Не отметилось: ${e}`,
    og_src_track: (table, n) => `Из трека, «${table}»${n ? `, строка ${n}` : ""}`,
    og_src_board: (slug, task) => `С доски ${slug}${task ? `, ${task}` : ""}: в треке этой задачи нет`,
    og_empty: "Ничего не в работе", og_empty_sub: "Задачи из трека и досок направлений появятся здесь: у кого они, на каком шаге и что их держит",
    og_err: "Трек задач не прочитался", og_err_sub: (e, boards) => `Причина: ${e}. ${boards ? "Задачи с досок направлений ниже на месте. " : ""}Попроси сессию, которая ведёт трек, поправить файл.`,
    og_old: "модуль «Дела» ещё старой версии, вкладке нужен его перезапуск", og_updated: (s) => `Трек обновлён ${s}`,
    rel_updated: (s) => `Обновлено ${s}`, rel_block: "Мешает", rel_step: "Дальше", rel_decide: "Решения за тобой",
    rc_add: "Комментировать", rc_you: "Ты", rc_ph: (to) => `Комментарий для ${to}`, rc_sending: "Отправляется",
    rc_files: "Картинки к комментарию не передаются: убери их из поля", rc_to: (s) => `→ ${s}`,
  },
  en: {
    todo: "To do", questions: "Questions", waits_you: (n) => `${n} waiting for you`,
    tab_now: "Waiting for you", tab_later: "Later", tab_done: "Done",
    sec_now: "Waiting for you", sec_progress: "At the agents, not on you",
    less_review: "Fold",
    kind: { asked: "Question", perm: "Permission", tool: "Tool", mcp: "Sign-in", wait: "Waits for you", action: "By hand", review: "To look" },
    perm_title: (tool, what) => (what ? `${tool}: ${what}` : `Allow ${tool}`),
    tool_title: (tool) => `Connect the ${tool} tool`, mcp_title: (s) => `Sign in to ${s}`,
    mcp_note: (who) => `Waiting: ${who}`, wait_title: (t) => (t ? t[0].toUpperCase() + t.slice(1) : t),
    answer_words: "Answer in words", send: "Send", allow: "Allow", deny: "Deny", connect: "Connect",
    not_needed: "Not needed", open_chat: "Chat", open_question: "Chat", reply: "Reply", in_words: "In words",
    later: "Later", do_it: "Delegate", do_it_text: (t) => `Do it yourself, without me: “${t}”`,
    not_needed_msg: "Not needed, do not wait for it from me.", ticked_tag: "Done", will_answer: "Will answer “Not needed”",
    close: "Close", to_reply: "Chat", tick_done: "Done", tick_not_needed: "Not needed: the session gets “Not needed”",
    mcp_not_needed: (s) => `No sign-in to ${s} needed, go on without it.`, ago: (s) => `${s} ago`,
    mark_done: (t) => `Mark done: ${t}`, undo: "Undo", back_now: "Bring back now",
    sending: "Sending…", sent: "Sent", failed: (e) => `Not sent: ${e}`, retry: "Retry",
    later_3h: "In 3 hours", later_evening: "This evening, 19:00", later_morning: "Tomorrow, 9:00",
    later_monday: "Monday, 9:00", later_week: "In a week",
    until: (s) => `until ${s}`, done_at: (s) => `done ${s}`,
    empty_now: "Nothing waits for you", empty_now_sub: "Questions, permissions and requests of sessions appear here",
    empty_later: "Nothing deferred", empty_later_sub: "“Later” on an item puts it here until the time you pick",
    empty_done: "Nothing ticked today", empty_done_sub: "Ticked items stay here for a day",
    loading: "Collecting…", error: "To-dos did not load", error_sub: (e) => `Reason: ${e}. “Retry” in a minute usually helps.`,
    unread: (n) => `${n} unread`,
    inbox: "Inbox", starred: "Starred", inbox_s: "Inbox", starred_s: "Starred",
    tab_now_s: "Now", tab_later_s: "Later", archive: "Archive", star: "Star", unstar: "Unstar",
    to_archive: "Archive", from_archive: "Unarchive", you_asked: (t) => `Your question${t ? `, ${t}` : ""}`,
    answered: (who, t) => `Answer: ${who}${t ? `, ${t}` : ""}`, open_thread: "open in chat",
    write_more: (who) => `Add: goes to ${who} as a new message`, to_whom: (n, hubToo) => (hubToo ? "the hub" : `session ${n}`),
    empty_inbox: "Inbox is empty", empty_inbox_sub: "Ask the hub anything, and the answer lands here",
    empty_starred: "No stars", empty_starred_sub: "Star an answer to keep it at hand",
    empty_archive: "Archive is empty", empty_archive_sub: "Archive what you have read, so the inbox stays short",
    fav: "Starred", fav_add: "Star", fav_remove: "Unstar", fav_n: (n) => `${n} ${n === 1 ? "message" : "messages"}`,
    fav_empty: "Nothing here yet", fav_empty_sub: "Star a message in a chat: it stays here, and the session learns it matters",
    row_fav_empty: "Messages you starred", opt_title: "To do, Questions, Starred",
    opt_hint: "Rows above the chats in the left list. These sections are always in the ☰ menu.",
    opt_todo: "To do in the left list", opt_q: "Questions in the left list", opt_fav: "Starred in the left list", fav_gone: "chat removed", fav_to: (s) => `you → ${s}`,
    fav_failed: "The star was not set", fav_err: "Starred did not load",
    fav_lost: "The message was not found in the chat's history: the chat is open", fav_seek: (n) => `Looking for the message in the chat's history${n ? ` · ${n} s` : "…"}`,
    back: "Back", row_todo_empty: "Nothing waits for you", row_q_empty: "Answers to your questions land here", cut: "The answer is long, read it whole in the chat", hub: "Hub", owner: "you",
    yesterday: "yesterday", min: "min", h: "h",
    group: { asked: "Answer questions", perm: "Allow", tool: "Connect tools", mcp: "Sign in to services",
      wait: "Waiting for your word", action: "Do by hand", review: "Look at results" },
    connect_all: "Connect all", sign_in: "Sign in", open: "Open", more_n: (n) => `${n} more`,
    your_task: (t) => `Your task: “${t}”`, mcp_link: "Open the sign-in",
    mcp_pending: "Sign-in started: the link appears in the “MCP waits for a login” band at the top of the page", mcp_done: "Already signed in",
    tab_ongoing: "In progress", tab_ongoing_s: "Ongoing",
    og: { you: "Waiting for you", devs: "In review and merge with developers", stuck: "Stuck", agents: "With the agents" },
    og_show: "Show", og_hide: "Fold", og_none: "Nobody", og_you: "you",
    og_today: "today", og_days: (n) => `${n} d`, og_stale: (n) => `No movement for ${n} ${n === 1 ? "day" : "days"}`,
    og_op: { done: "Done", stale: "Not relevant" }, og_undo: "Undo",
    og_continue: "Continue in chat", og_continue_in: (s) => `Continue in the ${s} chat`, og_chat: (s) => `chat ${s}`,
    og_op_label: (op, t) => `${op === "done" ? "Done" : "Not relevant"}: ${t}`,
    og_marked: (op) => op === "done" ? "Marked done" : "Marked not relevant",
    og_will_tell: (s) => `${s} will take it off the track`, og_will_tell_board: (s) => `${s} will close it on the board`,
    og_told: (s) => `Sent to ${s}`, og_mark_failed: (e) => `Not marked: ${e}`,
    og_more: (t) => `More: ${t}`,
    og_src_track: (table, n) => `From the track, “${table}”${n ? `, row ${n}` : ""}`,
    og_src_board: (slug, task) => `From the ${slug} board${task ? `, ${task}` : ""}: not in the track`,
    og_empty: "Nothing in progress", og_empty_sub: "Tasks of the track and the direction boards appear here: who holds them, at which step, what holds them",
    og_err: "The task track did not load", og_err_sub: (e, boards) => `Reason: ${e}. ${boards ? "The direction boards' tasks are below. " : ""}Ask the session that keeps the track to fix the file.`,
    og_old: "the To do module is still the old version, the tab needs it restarted", og_updated: (s) => `Track updated ${s}`,
    rel_updated: (s) => `Updated ${s}`, rel_block: "Blocked by", rel_step: "Next", rel_decide: "Up to you",
    rc_add: "Comment", rc_you: "You", rc_ph: (to) => `Comment for ${to}`, rc_sending: "Sending",
    rc_files: "Images are not passed with a comment: remove them from the field", rc_to: (s) => `→ ${s}`,
  },
};
let lang = "ru";
function plural(n, one, few, many) {
  const a = n % 10, b = n % 100;
  return a === 1 && b !== 11 ? one : a >= 2 && a <= 4 && (b < 12 || b > 14) ? few : many;
}

export default function register(hub) {
  lang = hub.lang === "ru" ? "ru" : "en";   // our own strings: Russian, English for every other page language
  const T = TEXT[lang];
  hub.addStyle("style.css");
  const el = (tag, cls, text) => hub.el(tag, cls || null, text ?? null);
  // the hub session, whatever this hub calls it (its kind is "hub"); "hub" is how the core addresses it too
  const hubName = () => (hub.snapshot()?.sessions || []).find((s) => s.kind === "hub" && s.state !== "removed")?.name || "hub";
  const isHub = (name) => name === "hub" || name === hubName();
  const who = (name) => (isHub(name) ? T.hub : name || T.owner);

  // ---------- data ----------
  const D = { data: null, error: null, loading: false, at: 0, seq: -1, timer: 0, gone: new Map(), busy: new Set(),
    ticked: new Map(), lockUntil: 0 };
  const listeners = new Set();
  async function load() {
    if (D.loading) { D.again = true; return; }
    D.loading = true;
    try {
      const r = await fetch(`${API}/items`, { headers: { "X-Hub": "1" } });
      const body = await r.json().catch(() => ({}));
      if (r.status === 503) D.error = D.data ? null : null;   // the module is reading the journal: stay "loading"
      else if (!r.ok) D.error = body.error || `HTTP ${r.status}`;
      else { D.data = body; D.error = null; }
    } catch (e) {
      D.error = String(e.message || e);
    }
    D.loading = false;
    D.at = Date.now();
    for (const f of listeners) f();
    if (D.again) { D.again = false; schedule(300); }
  }
  function schedule(ms = 0) {
    clearTimeout(D.timer);
    D.timer = setTimeout(load, ms);
  }
  // a snapshot means something changed: fetch again, at most once a second
  function onSnap(snap) {
    if (snap?.seq === D.seq) return;
    D.seq = snap?.seq;
    const wait = Math.max(0, 1000 - (Date.now() - D.at));
    schedule(D.data ? wait : 0);
  }
  setInterval(() => { if (document.visibilityState === "visible") load(); }, 60000);   // "later" comes back on time
  // what the chat does not show as a place to answer (the module's `drop`: the session has a card, or its reply has no "Waits for you") is not listed
  const visible = (it) => !D.gone.has(it.id) && !it.drop;
  const counts = () => {
    const d = D.data;
    if (!d) return { now: 0, unread: 0, later: 0 };
    return { now: d.now.filter(visible).length, unread: d.questions.filter((q) => q.unread && !q.archived).length,
      later: d.later.length };
  };
  function hide(id) {   // optimistic: an answered or ticked item leaves at once, the module confirms within seconds
    const at = Date.now();
    D.gone.set(id, at);
    setTimeout(() => { if (D.gone.get(id) === at) { D.gone.delete(id); redrawAll(); } }, 15000);
  }
  function unhide(id) { D.gone.delete(id); D.ticked.delete(id); }
  async function getJSON(path) {
    try {
      const r = await fetch(API + path, { headers: { "X-Hub": "1" } });
      const body = await r.json().catch(() => ({}));
      return r.ok ? { data: body } : { error: body.error || `HTTP ${r.status}` };
    } catch (e) { return { error: String(e.message || e) }; }
  }
  const newId = () => [...crypto.getRandomValues(new Uint8Array(12))].map((x) => x.toString(16).padStart(2, "0")).join("");

  // ---------- time ----------
  const hm = (ts) => new Date(ts * 1000).toLocaleTimeString(hub.locale || "ru", { hour: "2-digit", minute: "2-digit" });
  function ago(ts) {
    const s = Date.now() / 1000 - ts;
    if (s < 3600) return `${Math.max(1, Math.round(s / 60))} ${T.min}`;
    const d = new Date(ts * 1000), today = new Date();
    if (d.toDateString() === today.toDateString()) return s < 6 * 3600 ? `${Math.round(s / 3600)} ${T.h}` : hm(ts);
    const y = new Date(today); y.setDate(today.getDate() - 1);
    if (d.toDateString() === y.toDateString()) return T.yesterday;
    return d.toLocaleDateString(hub.locale || "ru", { day: "numeric", month: "short" });
  }
  function agoLong(ts) {   // "25 мин назад" for a relative time, a clock or a date as is
    const s = Date.now() / 1000 - ts, a = ago(ts);
    return s < 3600 || (s < 6 * 3600 && new Date(ts * 1000).toDateString() === new Date().toDateString()) ? T.ago(a) : a;
  }
  function when(ts) {   // for "until": today 19:00 / tomorrow 9:00 / Mon 9:00
    const d = new Date(ts * 1000), today = new Date();
    if (d.toDateString() === today.toDateString()) return hm(ts);
    return d.toLocaleDateString(hub.locale || "ru", { weekday: "short", day: "numeric", month: "short" }) + " " + hm(ts);
  }
  function laterOptions() {
    const now = new Date(), at = (d) => d.getTime() / 1000;
    const evening = new Date(now); evening.setHours(19, 0, 0, 0);
    const morning = new Date(now); morning.setDate(now.getDate() + 1); morning.setHours(9, 0, 0, 0);
    const monday = new Date(now); monday.setDate(now.getDate() + ((8 - now.getDay()) % 7 || 7)); monday.setHours(9, 0, 0, 0);
    const opts = [[T.later_3h, at(now) + 3 * 3600]];
    if (evening > now && at(evening) - at(now) > 3600) opts.push([T.later_evening, at(evening)]);
    opts.push([T.later_morning, at(morning)], [T.later_monday, at(monday)], [T.later_week, at(now) + 7 * 86400]);
    return opts;
  }

  // ---------- pieces ----------
  function iconSpan(file, cls = "") {
    const s = el("span", "td-ic " + cls);
    s.style.setProperty("--src", `url("${hub.url(file)}")`);
    s.setAttribute("aria-hidden", "true");
    return s;
  }
  function button(label, cls = "", onClick) {
    const b = el("button", "btn " + cls, label);
    b.type = "button";
    if (onClick) b.addEventListener("click", onClick);
    return b;
  }
  function emptyBox(title, sub, kind = "ok") {
    const box = el("div", "td-empty td-empty-" + kind);
    box.setAttribute("role", "status");
    const mark = el("span", "td-empty-mark");
    mark.append(iconSpan(kind === "err" ? "error.svg" : kind === "calm" ? "inbox.svg" : "checked.svg"));
    box.append(mark, el("p", "td-empty-title", title), el("p", "td-empty-sub", sub));
    return box;
  }
  // the "To do" empty state: one line at the column's start, as the rows (the big centered one stays for "Questions")
  function emptyLine(title, sub, kind = "ok") {
    const box = el("div", "td-empty-line td-empty-" + kind);
    box.setAttribute("role", "status");
    const mark = el("span", "td-empty-mark");
    mark.append(iconSpan(kind === "calm" ? "inbox.svg" : "checked.svg"));
    const t = el("div", "td-empty-txt");
    t.append(el("p", "td-empty-title", title), el("p", "td-empty-sub", sub));
    box.append(mark, t);
    return box;
  }
  function skeleton(n = 5) {
    const box = el("div", "td-skel");
    box.setAttribute("aria-busy", "true");
    box.setAttribute("aria-label", T.loading);
    for (let i = 0; i < n; i++) {
      const r = el("div", "td-skel-row");
      r.append(el("span", "td-skel-dot"), el("span", "td-skel-line"));
      r.lastChild.style.width = `${62 - i * 7}%`;
      box.append(r);
    }
    return box;
  }
  function errorBox(err, retry, title = T.error) {
    const box = emptyBox(title, T.error_sub(err), "err");
    box.setAttribute("role", "alert");
    box.append(button(T.retry, "", retry));
    return box;
  }
  // the view's own header, as a session's header in Clean (56 high, the title, a status pill, the tabs as .seg): the core
  // draws none for a plugin view, and a header of our own lets the "Questions" panel take the full height beside it
  function head(title, sub, tabs) {
    const box = el("header", "td-head");
    const back = button("", "quiet td-head-back", () => { location.hash = "#/sessions"; });
    back.append(iconSpan("back.svg"));
    back.setAttribute("aria-label", T.back);
    const h = el("h2", "td-h", title);
    box.append(back, h);
    if (sub) box.append(el("span", "pill td-pill", sub));
    box.append(el("span", "td-sp"), tabs);
    return box;
  }
  // tabs: the page's own segmented control (.seg, aria-pressed), so a theme draws them as its other switches
  function seg(tabs, current, onPick) {
    const g = el("div", "seg td-seg");
    g.setAttribute("role", "group");
    for (const [id, label, short, n] of tabs) {
      const b = el("button");
      const num = n == null ? null : el("span", "td-n", String(n));   // the count: a plain muted number, no dot (owner 30.11)
      if (short) {   // a very narrow header shows the short label; the full one stays for reading aloud
        b.append(el("span", "td-full", label), el("span", "td-short", short));
        b.setAttribute("aria-label", n == null ? label : `${label}: ${n}`);
      } else b.textContent = label;
      if (num) b.append(num);
      if (num && !short) b.setAttribute("aria-label", `${label}: ${n}`);
      b.type = "button";
      b.setAttribute("aria-pressed", String(id === current));
      b.addEventListener("click", () => onPick(id));
      g.append(b);
    }
    return g;
  }
  // a popover of "later" times; Esc or a click outside closes it, the first option takes the focus
  function laterMenu(anchor, onPick, keyboard) {
    document.querySelector(".td-menu")?.remove();
    const m = el("div", "td-menu");
    m.setAttribute("role", "menu");
    for (const [label, ts] of laterOptions()) {
      const b = el("button", "td-menu-i", label);
      b.type = "button";
      b.setAttribute("role", "menuitem");
      b.addEventListener("click", () => { close(); onPick(ts); });
      m.append(b);
    }
    const close = () => { m.remove(); document.removeEventListener("pointerdown", out, true); anchor.focus(); };
    const out = (e) => { if (!m.contains(e.target) && e.target !== anchor) { m.remove(); document.removeEventListener("pointerdown", out, true); } };
    m.addEventListener("keydown", (e) => {
      const items = [...m.querySelectorAll("button")], i = items.indexOf(document.activeElement);
      if (e.key === "Escape") { e.preventDefault(); close(); }
      if (e.key === "ArrowDown") { e.preventDefault(); items[(i + 1) % items.length].focus(); }
      if (e.key === "ArrowUp") { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
    });
    document.addEventListener("pointerdown", out, true);
    anchor.after(m);
    const first = m.querySelector("button");
    if (keyboard) first?.focus(); else { first?.focus({ focusVisible: false }); }
  }

  async function mark(it, op, extra = {}) {
    const key = it.id + ":" + op;
    if (D.busy.has(key)) return { error: null };   // a quick second click does nothing
    D.busy.add(key);
    if (op === "undone" || op === "unlater") { unhide(it.id); redrawAll(); }   // back in the list at once, not in 15 s
    const r = await hub.post(`${API}/mark`, { id: it.id, op, title: it.title, who: it.who, ...extra });
    D.busy.delete(key);
    if (!r.error) await load();
    else if (hub.capabilities?.banner) hub.banner(r.error);
    return r;
  }

  // ---------- "To do" ----------
  const todoState = { tab: "now", agentsOpen: false, reviewOpen: false, open: new Map(), inputs: new Map(), status: new Map(), expanded: new Set(), links: new Map() };
  const titleOf = (it) => it.kind === "perm" ? T.perm_title(it.tool, it.title !== it.tool ? it.title : "")
    : it.kind === "tool" ? T.tool_title(it.tool) : it.kind === "mcp" ? T.mcp_title(it.server)
    : it.kind === "wait" ? T.wait_title(it.title) : it.title;
  const noteOf = (it) => it.kind === "mcp" ? T.mcp_note((it.sessions || []).map(who).join(", ")) : it.note;

  function setStatus(it, text, kind = "") {
    if (text) todoState.status.set(it.id, { text, kind }); else todoState.status.delete(it.id);
    redrawTodo();
  }
  async function act(it, path, body, retry = true) {
    if (D.busy.has(it.id)) return;
    D.busy.add(it.id);
    setStatus(it, T.sending);
    const res = await hub.post(path, retry ? { ...body, client_id: newId() } : body);
    D.busy.delete(it.id);
    if (res.error) { setStatus(it, T.failed(res.error), "err"); return; }
    setStatus(it, "");
    hide(it.id);
    redrawAll();
    schedule(800);
  }
  const answer = (it, text) => act(it, "/api/answer", { session: it.who, request_id: it.request_id, answers: { [it.question]: text } });

  const SENT_SHOWN = 6000;   // how long "Sent" stays on an item after a reply from its own field
  function wordsField(it, place, mode) {
    // an inline field under the item: the core's own composer (hub.input) — draft, Enter, voice — to the item's session
    let f = todoState.inputs.get(it.id + mode);
    if (!f) {
      if (mode === "answer") {
        const form = el("form", "td-words");
        const inp = el("textarea", "td-words-in");
        inp.rows = 1;
        inp.placeholder = T.answer_words;
        inp.setAttribute("aria-label", T.answer_words);
        const go = button(T.send, "primary");
        go.type = "submit";
        form.append(inp, go);
        form.addEventListener("submit", (e) => { e.preventDefault(); const v = inp.value.trim(); if (v) answer(it, v); });
        inp.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
        f = { node: form, focus: () => inp.focus() };
      } else {
        // one draft key per field: the "hand to the agent" text must not open in "Reply" (review №4)
        // the field closes once the words are sent, and with it the core's "Sent to …" under it: the item says it instead
        // for a while, or the owner, seeing the same item with its "Reply", takes the reply for lost and says it again
        // (a voice reply was recorded and sent a second time so)
        f = hub.input({ to: it.who, key: `todo:${it.id}:${mode}`, placeholder: mode === "do" ? T.do_it : T.reply,
          onSent: () => {
            todoState.open.delete(it.id);
            setStatus(it, T.sent);
            setTimeout(() => { if (todoState.status.get(it.id)?.text === T.sent) setStatus(it, ""); }, SENT_SHOWN);
          } });
        if (mode === "do" && !f.draft?.()?.text) f.set?.({ text: T.do_it_text(titleOf(it)) });
      }
      todoState.inputs.set(it.id + mode, f);
    }
    place.append(f.node);
    return f;
  }

  // A tick keeps the row in place for a few seconds as "Done: … · Undo", and for a moment after any tick the other
  // ticks take no clicks: a quick double or triple click lands on the same row, not on the ones that move up (review №1).
  // Every item has a tick (owner 09.11). What a session waits for (a card, a permission, a tool, a sign-in, "waits for
  // your word") gets "Не нужно" in words when the hold ends, so the session does not go on waiting; "Cancel" before
  // that sends nothing. A by-hand item or a result is only marked, and "Undo" opens it again later too
  const TICK_HOLD = 5000, TICK_LOCK = 700;
  async function tick(it, where, r) {
    if (Date.now() < D.lockUntil || D.ticked.has(it.id)) return;
    D.lockUntil = Date.now() + TICK_LOCK;
    const list = where === "review" ? D.data.review : D.data.now;
    const t = { it, where, at: Date.now(), after: list[list.findIndex((x) => x.id === it.id) - 1]?.id ?? null, h: r.offsetHeight,
      answer: !it.back };
    D.ticked.set(it.id, t);
    hide(it.id);
    redrawAll();
    setTimeout(() => leave(it.id, async () => {
      if (D.ticked.get(it.id) !== t) return;   // cancelled
      D.ticked.delete(it.id);
      if (t.answer) {
        hide(it.id);
        redrawTodo();
        const res = await notNeeded(it);
        if (res.error) { unhide(it.id); setStatus(it, T.failed(res.error), "err"); redrawAll(); return; }
        schedule(800);
      }
      redrawTodo();
    }), TICK_HOLD);
    if (!t.answer) {
      const res = await mark(it, "done");
      if (res.error) { unhide(it.id); redrawAll(); }
    }
  }
  function untick(t) {
    const back = () => todoScroll?.querySelector(`.td-row[data-id="${CSS.escape(t.it.id)}"] .td-check`)?.focus();   // focus stays on the item
    if (t.answer) { unhide(t.it.id); redrawAll(); back(); }   // nothing was sent yet: the item is simply back
    else mark(t.it, "undone").then(back);
  }
  // a ticked item keeps its card (owner 09.11: not folded into one line): the same height and look, the tick on, the title
  // struck through, "Undo" in place of "Later"; its buttons take no clicks until it leaves
  function tickedRow(t) {
    const r = row(t.it, t.where);
    r.classList.add("td-ticked");
    const check = el("button", "td-check on");
    check.type = "button";
    check.append(iconSpan("checkmark.svg"));
    check.setAttribute("aria-label", `${T.undo}: ${titleOf(t.it)}`);
    check.setAttribute("aria-pressed", "true");
    check.addEventListener("click", () => { if (Date.now() >= D.lockUntil) untick(t); });
    check.addEventListener("mousedown", (e) => { if (e.detail > 1) e.preventDefault(); });
    r.querySelector(":scope > .td-check").replaceWith(check);
    const body = r.querySelector(":scope > .td-body");
    for (const x of r.querySelectorAll(".td-acts, .td-words, .td-detail")) x.inert = true;
    const st = el("span", "td-tag td-tag-ticked", t.answer ? T.will_answer : T.ticked_tag);
    st.setAttribute("role", "status");
    body.querySelector(".td-meta")?.append(st);
    const side = r.querySelector(":scope > .td-side");
    side.replaceChildren(button(T.undo, "quiet", () => untick(t)));
    return r;
  }
  // the hold is over: the card fades and closes its gap, then the list is drawn without it
  function leave(id, done) {
    const r = todoScroll?.querySelector(`.td-row.td-ticked[data-id="${CSS.escape(id)}"]`);
    if (!r || matchMedia("(prefers-reduced-motion: reduce)").matches) return done();
    const h = r.offsetHeight;
    r.style.overflow = "hidden";
    r.animate([{ opacity: 1, height: `${h}px` }, { opacity: 0, height: `${h}px`, offset: 0.45 },
      { opacity: 0, height: "0px", paddingTop: 0, paddingBottom: 0 }], { duration: 320, easing: "cubic-bezier(.2, 0, 0, 1)" })
      .finished.then(done, done);
  }
  function withTicked(list, where) {   // the visible list with the ticked rows back in their places
    const out = [...list];
    for (const t of D.ticked.values()) {
      if (t.where !== where) continue;
      const i = t.after == null ? 0 : out.findIndex((x) => (x.id ?? x.ticked?.it.id) === t.after) + 1;
      out.splice(i > 0 || t.after == null ? i : out.length, 0, { ticked: t });
    }
    return out;
  }
  // "Не нужно" for what a session waits for, then the mark (so the item shows in "Done"); {error} when it did not go
  async function notNeeded(it) {
    const id = newId();
    let res;
    if (it.kind === "asked") {
      const qs = it.qs?.length ? it.qs : [it.question];
      res = await hub.post("/api/answer", { session: it.who, request_id: it.request_id, client_id: id,
        answers: Object.fromEntries(qs.map((q) => [q, T.not_needed])) });
    } else if (it.kind === "perm") {
      res = await hub.post("/api/permission", { session: it.who, request_id: it.request_id, behavior: "deny", message: T.not_needed, client_id: id });
    } else if (it.kind === "tool") {
      res = await hub.post("/api/tools", { session: it.who, tool: it.tool, action: "deny", reason: T.not_needed });
    } else if (it.kind === "mcp") {
      for (const n of it.sessions || [it.who]) {
        res = await hub.post("/api/send", { session: n, text: T.mcp_not_needed(it.server), client_id: newId() });
        if (res.error) break;
      }
    } else {
      res = await hub.post("/api/send", { session: it.who, text: T.not_needed_msg, client_id: id });
    }
    if (res?.error) return res;
    await mark(it, "done");
    return {};
  }

  // ---------- a row of variant C "by kind" (owner 10.11): the group says the verb, the row only its object ----------
  // tick · [header] short name · who and when · the main action · "…". The name or "…" opens the row: the whole text, the
  // other answers, "Later", "Hand to the agent", "Open chat". A ticked row keeps this look until it leaves (tickedRow)
  const shortOf = (it) => it.short || titleOf(it);
  const quickOpts = (it) => it.kind === "asked" && it.options?.length && it.options.length <= 2 && it.options.join("").length <= 20;
  let faces = null;
  import("/static/js/dom.js").then((m) => { if (typeof m.avatarNode === "function") { faces = m; redrawTodo(); } }).catch(() => {});
  // the session's picture as the list draws it (the theme's image for its emoji); an executor without its own takes the
  // picture of whoever raised it; a direction its compass; nobody — no picture
  function face(name) {
    if (!faces || !name) return null;
    const list = hub.snapshot()?.sessions || [];
    let s = list.find((x) => x.name === name), emoji = "";
    for (let i = 0; s && i < 6 && !emoji; i++) {
      emoji = s.icon || (s.kind === "hub" ? "🧠" : s.role === "agent" ? "🤖" : s.backlog === s.name ? "🧭" : "");
      s = s.raised_by ? list.find((x) => x.name === s.raised_by) : null;
    }
    if (!emoji) return null;
    const a = faces.avatarNode(emoji, "td-av");
    a.setAttribute("aria-hidden", "true");
    a.removeAttribute("role");
    return a;
  }
  function fullOf(it) {   // the whole text behind the short name, as paragraphs
    if (it.kind === "asked") return [it.question || it.title, ...(it.qs || []).slice(1)].filter(Boolean);
    if (it.kind === "perm") return [T.perm_title(it.tool, it.title !== it.tool ? it.title : ""), it.note].filter(Boolean);
    if (it.kind === "mcp") return [T.mcp_title(it.server), noteOf(it)];
    if (it.kind === "tool") return [T.tool_title(it.tool), it.note].filter(Boolean);
    if (it.kind === "review") return [it.title, it.note ? T.your_task(it.note) : ""].filter(Boolean);
    return [titleOf(it), it.note].filter(Boolean);
  }
  const expand = (it, mode) => {
    todoState.expanded.add(it.id);
    if (mode) todoState.open.set(it.id, mode);
    redrawTodo();
    if (mode) todoState.inputs.get(it.id + mode)?.focus();
    else todoScroll?.querySelector(`.td-row[data-id="${CSS.escape(it.id)}"] .td-detail button`)?.focus();
  };
  const goChat = (it) => {
    if (it.kind === "wait" && it.row) return openFav({ who: it.who, target: String(it.row), gone: false });   // to the line that asks, lit
    location.hash = `#/s/${encodeURIComponent(it.who)}`;
  };
  async function signIn(it) {   // as "Sign in" on the page's own "MCP waits for a login" band: the core runs it
    if (D.busy.has(it.id)) return;
    D.busy.add(it.id);
    setStatus(it, T.sending);
    const r = await hub.post("/api/mcp/login", { server: it.server, fp: it.fp ?? "" });
    D.busy.delete(it.id);
    const why = r.data?.why ? `: ${r.data.why}` : "";
    if (r.error) return setStatus(it, T.failed(r.error + why), "err");
    if (r.data?.done) { setStatus(it, T.mcp_done); return schedule(800); }
    todoState.links.set(it.id, r.data?.url || "");
    setStatus(it, r.data?.url ? "" : T.mcp_pending);
  }
  async function connectAll(list, b) {   // one press, one request per tool; a second press while it runs does nothing
    if (D.busy.has("tools:all")) return;
    D.busy.add("tools:all");
    b.disabled = true;
    for (const it of list) if (!D.busy.has(it.id) && !D.gone.has(it.id)) await act(it, "/api/tools", { session: it.who, tool: it.tool, action: "approve", reason: "" }, false);
    D.busy.delete("tools:all");
    redrawTodo();
  }
  // the main action beside the name; on a narrow column the quiet second one moves into the open row (td-wide)
  function mainActs(it) {
    const out = [];
    if (todoState.expanded.has(it.id)) return out;   // the open card keeps its buttons in one row under the text
    if (it.kind === "asked") {
      // short options right in the row; on a narrow column "Reply" opens the row with them (they would squeeze the text)
      if (quickOpts(it)) out.push(...it.options.map((o) => button(o, "td-wide", () => answer(it, o))), button(T.reply, "td-narrow", () => expand(it)));
      else out.push(button(T.reply, "", () => expand(it)));
    } else if (it.kind === "perm") {
      out.push(button(T.allow, "primary", () => act(it, "/api/permission", { session: it.who, request_id: it.request_id, behavior: "allow", message: "" })),
        button(T.deny, "quiet td-wide", () => act(it, "/api/permission", { session: it.who, request_id: it.request_id, behavior: "deny", message: "" })));
    } else if (it.kind === "tool") {
      out.push(button(T.connect, "primary", () => act(it, "/api/tools", { session: it.who, tool: it.tool, action: "approve", reason: "" }, false)),
        button(T.not_needed, "quiet td-wide", () => act(it, "/api/tools", { session: it.who, tool: it.tool, action: "deny", reason: "" }, false)));
    } else if (it.kind === "mcp") out.push(button(T.sign_in, "", () => signIn(it)));
    else if (it.kind === "wait") out.push(button(T.reply, "", () => expand(it, "reply")));
    else if (it.kind === "review") out.push(button(T.open, "", () => goChat(it)));
    return out;
  }
  // ---- the open row as a decision (the ask on top, the context under it, the answers, then the item's own management) ----
  const SENT = /(?<=[.!?…»])\s+(?=[«"“A-ZА-ЯЁ0-9])/;
  const REC = /\s*\((?:Recommended|рекомендую)\)\s*$/i;
  // the ask of a card: its last sentence with "?" (the question itself); the rest, in its order, is the context
  function splitAsk(it) {
    const paras = fullOf(it);
    if (it.kind === "wait") return { lead: it.title, ctx: it.note && it.ask !== false ? [it.note] : [] };
    if (it.kind !== "asked") return { lead: paras[0], ctx: paras.slice(1) };
    const text = paras[0] || "", ps = text.split(/\n\s*\n/);
    for (let i = ps.length - 1; i >= 0; i--) {
      const ss = ps[i].split(SENT), j = ss.map((x) => x.trim().replace(/[»"”)]+$/, "").endsWith("?")).lastIndexOf(true);
      if (j < 0) continue;
      const lead = ss[j], rest = [...ss.slice(0, j), ...ss.slice(j + 1)].join(" ").trim();
      return { lead, ctx: [...ps.slice(0, i), ...(rest ? [rest] : []), ...ps.slice(i + 1), ...paras.slice(1)] };
    }
    const first = text.split(SENT)[0];   // no question in it: the first sentence says what it is
    return { lead: first, ctx: [text.slice(first.length).trim(), ...paras.slice(1)].filter(Boolean) };
  }
  // paragraphs: a long single one is cut by sentences into short ones; "– …" lines are lists; a «quoted» draft is set apart
  function ctxBox(paras) {
    const box = el("div", "td-ctx");
    for (const raw of paras) {
      for (const block of raw.replace(/^[ \t]*[–—•]\s+/gm, "- ").split(/\n\s*\n/)) {
        if (!block.trim()) continue;
        if (!block.includes("\n") && block.length > 240) {
          let cur = "";
          for (const x of block.split(SENT)) { if (cur && (cur + " " + x).length > 320) { box.append(md(cur)); cur = x; } else cur = cur ? `${cur} ${x}` : x; }
          if (cur) box.append(md(cur));
        } else {
          const m = md(block);
          if (block.trim().startsWith("«")) m.classList.add("td-quote");
          box.append(m);
        }
      }
    }
    return box;
  }
  // the open card: the title above is the ask itself (said once), here the context in two lines at most, then ONE row of
  // buttons — the decision first (filled), the other answers as chips, the item's own management quiet (owner 01.12)
  function detailV(it, where) {
    const { ctx } = splitAsk(it), out = [];
    if (ctx.length) {
      const c = ctxBox(ctx);
      c.title = ctx.join("\n");
      out.push(c);
    }
    if (where === "now" || where === "review") out.push(...answersV(it));
    return out;
  }
  const deny = (it) => act(it, "/api/permission", { session: it.who, request_id: it.request_id, behavior: "deny", message: "" });
  const allow = (it) => act(it, "/api/permission", { session: it.who, request_id: it.request_id, behavior: "allow", message: "" });
  const toolDo = (it, action) => act(it, "/api/tools", { session: it.who, tool: it.tool, action, reason: "" }, false);
  function answersV(it) {
    const row = el("div", "td-acts td-acts-r");
    const add = (cls, label, fn) => { const b = button(label, cls, fn); row.append(b); return b; };
    if (it.kind === "asked" && it.options?.length) {   // the recommended answer (or the first) is filled; no descriptions: a button is a word or two
      const at = Math.max(0, it.options.findIndex((o) => REC.test(o)));
      it.options.forEach((o, i) => add(i === at ? "primary" : "td-chip", o.replace(REC, ""), () => answer(it, o)));
      if (todoState.open.get(it.id) !== "answer") add("quiet", T.in_words, () => expand(it, "answer"));
    } else if (it.kind === "asked") add("td-chip", T.open_question, () => goChat(it));
    else if (it.kind === "perm") { add("primary", T.allow, () => allow(it)); add("td-chip", T.deny, () => deny(it)); }
    else if (it.kind === "tool") { add("primary", T.connect, () => toolDo(it, "approve")); add("td-chip", T.not_needed, () => toolDo(it, "deny")); }
    else if (it.kind === "mcp") add("primary", T.sign_in, () => signIn(it));
    else if (it.kind === "wait") { if (todoState.open.get(it.id) !== "reply") add("td-chip", T.reply, () => expand(it, "reply")); }
    else if (it.kind === "review") add("td-chip", T.open, () => goChat(it));
    const later = add("quiet", T.later, (e) => laterMenu(e.currentTarget, async (ts) => { hide(it.id); redrawAll(); await mark(it, "later", { until: ts }); }, e.detail === 0));
    later.setAttribute("aria-haspopup", "menu");
    if (it.who && it.kind === "action") add("quiet", T.do_it, () => expand(it, "do"));
    if (it.who && it.kind !== "review" && it.kind !== "asked" || it.who && it.kind === "asked" && it.options?.length) add("quiet", T.open_chat, () => goChat(it));
    const mode = todoState.open.get(it.id), box = [row];
    if (mode) { const f = el("div", "td-fieldbox"); wordsField(it, f, mode); box.push(f); }
    return box;
  }
  function row(it, where) {
    if (it.ticked) return tickedRow(it.ticked);
    const done = where === "done", flat = where === "later" || done;
    const open = todoState.expanded.has(it.id);
    const r = el("article", "td-row td-k-" + it.kind + (done ? " td-done" : "") + (open ? " td-open" : ""));
    r.dataset.id = it.id;
    // every item has a tick; a done one that cannot come back (the session got its answer) is only a mark
    let check;
    if (done && !it.back) {
      check = el("span", "td-check on");
      check.append(iconSpan("checkmark.svg"));
      check.setAttribute("aria-hidden", "true");
    } else {
      check = el("button", "td-check" + (done ? " on" : ""));
      check.type = "button";
      if (done) check.append(iconSpan("checkmark.svg"));
      check.setAttribute("aria-label", done ? `${T.undo}: ${shortOf(it)}` : T.mark_done(shortOf(it)));
      check.setAttribute("aria-pressed", String(done));
      check.addEventListener("click", () => (done ? mark(it, "undone") : tick(it, where, r)));
      check.addEventListener("mousedown", (e) => { if (e.detail > 1) e.preventDefault(); });   // no text selection on a fast repeat
      if (!done) check.title = it.back ? T.tick_done : T.tick_not_needed;   // the tick is "Не нужно" for what a session waits for
    }
    const body = el("div", "td-body");
    const line = el("div", "td-line");
    const name = el("button", "td-name");
    name.type = "button";
    name.setAttribute("aria-expanded", String(open));
    name.append(el("span", "td-obj", (open ? splitAsk(it).lead : "") || shortOf(it)));   // open: the ask whole, said once
    name.addEventListener("click", () => { if (open) todoState.expanded.delete(it.id); else todoState.expanded.add(it.id); redrawTodo(); });
    const meta = el("span", "td-meta");
    const pic = it.who ? face(it.who) : null;
    if (pic) meta.append(pic);
    if (it.who) { const w = el("span", "td-who", who(it.who)); w.title = who(it.who); meta.append(w); }
    meta.append(el("span", "td-at", where === "later" ? T.until(when(it.until)) : done ? T.done_at(agoLong(it.done)) : ago(it.since)));
    if (flat) meta.append(el("span", "td-tag td-tag-" + it.kind, T.kind[it.kind] || it.kind));
    line.append(name, meta);
    body.append(line);
    let detail = null;   // under the name and the actions, across both (the row's second line of its grid)
    if (open) {
      detail = el("div", "td-detail");
      detail.append(...detailV(it, where));
      const mode = todoState.open.get(it.id);
      if (mode && !done) wordsField(it, detail, mode);
    }
    const st = todoState.status.get(it.id), link = todoState.links.get(it.id);
    if (st) {
      const s = el("p", "td-status" + (st.kind ? " " + st.kind : ""), st.text);
      s.setAttribute("role", st.kind === "err" ? "alert" : "status");
      body.append(s);
    }
    if (link) {
      const a = el("a", "td-status td-link", T.mcp_link);
      a.href = link; a.target = "_blank"; a.rel = "noopener";
      body.append(a);
    }
    const side = el("div", "td-side");
    if (where === "now" || where === "review") side.append(...mainActs(it));
    else if (where === "later") side.append(button(T.back_now, "quiet", () => mark(it, "unlater")));
    else if (done && it.back) side.append(button(T.undo, "quiet", () => mark(it, "undone")));
    const toggle = () => { if (open) todoState.expanded.delete(it.id); else todoState.expanded.add(it.id); redrawTodo(); };
    // no "…": a click on the row opens it; the name stays the keyboard's button
    r.classList.add("td-click");
    r.addEventListener("click", (e) => { if (!e.target.closest("button, a, input, textarea, form, .td-detail, .td-menu") && !getSelection()?.toString()) toggle(); });
    r.append(check, body, side);
    if (detail) r.append(detail);
    return r;
  }
  // a group: its icon and verb, the count, "Connect all" for two tools or more; results to look at show three, then "N more"
  const GROUPS = ["asked", "perm", "tool", "mcp", "wait", "action", "review"];
  const GROUP_ICON = { asked: "question-mark.svg", perm: "shield.svg", tool: "plug.svg", mcp: "key.svg", wait: "chat.svg", action: "hand.svg", review: "eye.svg" };
  const REVIEW_SHOW = 3;
  function groups(col, list) {
    for (const k of GROUPS) {
      const g = list.filter((x) => (x.kind ?? x.ticked?.it.kind) === k);
      if (!g.length) continue;
      const sec = el("section", "td-group td-g-" + k);
      const live = g.filter((x) => !x.ticked);
      const h = el("h2", "td-gh");
      h.append(iconSpan(GROUP_ICON[k]), el("span", "td-gh-t", T.group[k]), el("span", "td-gh-n", String(live.length || g.length)));
      // "Connect all": in the header on a wide column, the group's last line on a narrow one (the verb stays whole)
      const all = k === "tool" && live.length > 1 ? ["quiet td-gh-all td-wide", "quiet td-more td-narrow"].map((cls) => {
        const b = button(T.connect_all, cls, () => connectAll(live, b));
        if (D.busy.has("tools:all")) b.disabled = true;
        return b;
      }) : [];
      if (all.length) h.append(all[0]);
      sec.setAttribute("aria-label", T.group[k]);
      sec.append(h);
      const where = k === "review" ? "review" : "now";
      const shown = k === "review" && !todoState.reviewOpen && g.length > REVIEW_SHOW + 1 ? g.slice(0, REVIEW_SHOW) : g;
      for (const it of shown) sec.append(row(it, where));
      if (all.length) sec.append(all[1]);
      if (shown.length < g.length || (k === "review" && todoState.reviewOpen && g.length > REVIEW_SHOW + 1)) {
        const t = button(todoState.reviewOpen ? T.less_review : T.more_n(g.length - shown.length), "quiet td-more",
          () => { todoState.reviewOpen = !todoState.reviewOpen; redrawTodo(); });
        t.setAttribute("aria-expanded", String(todoState.reviewOpen));
        sec.append(t);
      }
      col.append(sec);
    }
  }
  function progRow(p) {   // the whole row opens the chat (review №15)
    const r = el("a", "td-prog");
    r.href = `#/s/${encodeURIComponent(p.who)}`;
    const b = el("div", "td-body");
    b.append(el("p", "td-prog-title", p.title || p.id));
    const bits = [who(p.who)];
    if (p.of) bits.push(`${p.step}/${p.of}`);
    if (p.recap) bits.push(p.recap);
    b.append(el("p", "td-prog-meta", bits.join(" · ")));
    r.append(el("span", "td-prog-dot" + (p.busy ? " busy" : "")), b, el("span", "td-prog-at", ago(p.since)));
    return r;
  }
  // ---------- "In progress": the owner's open tasks (variant A "summary", owner 10.11) ----------
  // The module gives them from the track and the direction boards (ongoing.py); a row: the product, the task, who holds it,
  // how long without movement (a clock from 5 days); under it the owner's next step in bold and the state in one line.
  const OG_GROUPS = [["you", "user.svg"], ["devs", "merge.svg"], ["stuck", "pause.svg"], ["agents", "compass.svg"]];
  const STALE = 5;
  function daysOf(ts) {   // by calendar days: "04.11" seen on 11.11 is 7 days whatever the hour
    if (ts == null) return null;
    const a = new Date(ts * 1000), b = new Date();
    a.setHours(0, 0, 0, 0); b.setHours(0, 0, 0, 0);
    return Math.max(0, Math.round((b - a) / 86400000));
  }
  function ogDays(ts) {
    const n = daysOf(ts);
    if (n == null) return null;
    const s = el("span", "og-days" + (n >= STALE ? " stale" : ""));
    if (n >= STALE) {
      s.append(iconSpan("clock.svg"), el("span", "", T.og_days(n)));
      s.title = T.og_stale(n);
      s.setAttribute("aria-label", T.og_stale(n));
    } else s.textContent = n === 0 ? T.og_today : T.og_days(n);
    return s;
  }
  const initials = (n) => n.split(/\s+/).filter(Boolean).map((w) => w[0]).join("").slice(0, 2).toUpperCase();
  function ogFace(t) {
    let a = null;
    if (t.holder_kind === "session" || t.holder_kind === "direction") a = face(t.holder);
    if (!a) {
      a = el("span", "og-face" + (t.holder_kind === "none" ? " none" : t.holder_kind === "person" ? "" : " tile"));
      if (t.holder_kind === "owner") { a.classList.remove("tile"); a.append(iconSpan("user.svg")); }
      else if (t.holder_kind === "person") a.textContent = initials(t.holder);
      else if (t.holder_kind !== "none") a.append(iconSpan("compass.svg"));
    }
    a.setAttribute("aria-hidden", "true");
    return a;
  }
  const firstWord = (x) => (x || "").trim().split(/[\s,]/)[0].toLowerCase();
  function ogRow(t) {
    const g = t.group, open = todoState.expanded.has(t.id);
    const r = el("article", "og-row og-g-" + g + (open ? " open" : ""));
    r.dataset.id = t.id;
    const toggle = () => { if (open) todoState.expanded.delete(t.id); else todoState.expanded.add(t.id); redrawTodo(); };
    const name = el("button", "og-name");
    name.type = "button";
    name.setAttribute("aria-expanded", String(open));
    name.setAttribute("aria-label", T.og_more(t.title));
    // the product; without one — the chat the task lives in, when the row does not name it as its holder
    const tag = t.product || (t.session && (g === "you" || t.session !== t.holder) ? t.session : "");
    if (tag) name.append(el("span", "og-tag", tag));
    name.append(el("span", "og-what", t.title));
    name.addEventListener("click", toggle);
    const meta = el("span", "og-meta");
    if (g !== "you") {   // "Waiting for you" is yours: the holder would only repeat it
      meta.append(ogFace(t));
      const w = el("span", "og-who" + (t.holder_kind === "none" ? " none" : ""),
        t.holder_kind === "none" ? T.og_none : t.holder_kind === "owner" ? T.og_you : t.holder);
      w.title = w.textContent;
      meta.append(w);
    }
    const days = ogDays(t.moved);
    if (days) meta.append(days);
    r.append(name, meta);
    // the second line: the owner's next step in bold, then the state; when the step and the state say the same (one verb),
    // the state alone, in bold
    const st = el("p", "og-status");
    if (g === "you" && t.next && firstWord(t.next) !== firstWord(t.status)) {
      st.append(el("b", "og-next", t.next));
      if (t.status) st.append(el("span", "og-sep", " · "), el("span", "", t.status));
    } else if (g === "you" && (t.status || t.next)) st.append(el("b", "og-next", t.status || t.next));
    else if (t.status) st.append(el("span", "", t.status));
    if (st.childNodes.length) r.append(st);
    if (open) {
      const d = el("div", "og-detail");
      for (const p of String(t.step || t.about || "").split(/\n+/).filter(Boolean)) d.append(el("p", "og-full", p));
      const marks = el("div", "td-acts og-marks");
      // "Continue in chat" (owner 10.11): the chat of the session that leads the task — the module picks it (its
      // direction when the session is closed, the track's keeper when none), as a click on the chat in the list
      const chat = t.chat || t.session;
      if (chat) {
        const c = button(T.og_continue, "primary og-continue", () => { location.hash = `#/s/${encodeURIComponent(chat)}`; });
        c.setAttribute("aria-label", T.og_continue_in(isHub(chat) ? T.hub : chat));
        c.title = c.getAttribute("aria-label");
        marks.append(c);
      }
      if (t.key) {   // the owner takes a task off: the module hides it and, after "Undo" is gone, tells its keeper
        for (const op of ["done", "stale"]) {
          const b = button(T.og_op[op], "og-op og-op-" + op, () => ogMark(t, op));
          b.setAttribute("aria-label", T.og_op_label(op, t.title));
          b.addEventListener("mousedown", (e) => { if (e.detail > 1) e.preventDefault(); });
          marks.append(b);
        }
        if (OG_ERR.has(t.key)) {
          const e = el("p", "td-status err og-mark-err", T.og_mark_failed(OG_ERR.get(t.key)));
          e.setAttribute("role", "alert");
          marks.append(e);
        }
      }
      if (marks.childNodes.length) d.append(marks);
      const acts = el("div", "og-acts");
      const src = t.src || {};
      const from = src.kind === "board" ? T.og_src_board(src.slug, src.task) : T.og_src_track(src.table || "", src.n);
      acts.append(el("span", "og-src", chat ? `${from} · ${T.og_chat(isHub(chat) ? T.hub : chat)}` : from));
      d.append(acts);
      r.append(d);
    }
    return r;
  }
  // "Done" / "Not relevant" (owner 10.11): the row turns into "Marked: … · Undo" in its place for OG_HOLD, then leaves;
  // the module hides the task at once and tells the track's keeper (a board task — its direction's lead) once the undo
  // window is over (ongoing.HOLD, a little longer than ours). A quick double click lands on nothing: the mark is one per
  // task, the module takes a repeat as the same mark, and "Undo" takes no click for OG_LOCK after it appears
  const OG_HOLD = 5000, OG_LOCK = 700;
  const OG = new Map(), OG_GONE = new Map(), OG_ERR = new Map();   // key → the marked row; key → when it left; key → a refusal
  const ogHidden = (t) => Date.now() - (OG_GONE.get(t.key) ?? -Infinity) < 60000;   // the module drops it by then
  async function ogMark(t, op) {
    if (!t.key || OG.has(t.key) || OG_GONE.has(t.key) || Date.now() < D.lockUntil) return;
    D.lockUntil = Date.now() + OG_LOCK;
    const list = (D.data?.ongoing?.tasks || []).filter((x) => x.group === t.group);
    const m = { t, op, at: Date.now(), after: list[list.findIndex((x) => x.key === t.key) - 1]?.key ?? null };
    OG.set(t.key, m);
    OG_ERR.delete(t.key);
    todoState.expanded.delete(t.id);
    redrawTodo();
    drawTodoBar();
    todoScroll?.querySelector(`.og-marked[data-id="${CSS.escape(t.id)}"] .og-undo`)?.focus();
    const r = await hub.post(`${API}/ogmark`, { key: t.key, op });
    if (r.error) {   // nothing hidden, nothing will go: the row is back, open, with the reason
      if (OG.get(t.key) === m) OG.delete(t.key);
      OG_ERR.set(t.key, r.error);
      todoState.expanded.add(t.id);
      redrawTodo();
      drawTodoBar();
      return;
    }
    setTimeout(() => {
      if (OG.get(t.key) !== m) return;   // undone
      const r = todoScroll?.querySelector(`.og-marked[data-id="${CSS.escape(t.id)}"]`);
      const had = r?.contains(document.activeElement);
      const next = r?.nextElementSibling?.querySelector?.(".og-name");
      ogLeave(r, () => {
        if (OG.get(t.key) !== m) return;
        OG.delete(t.key);
        OG_GONE.set(t.key, Date.now());
        redrawTodo();
        drawTodoBar();
        if (had) (next?.isConnected ? next : todoScroll?.querySelector(".og-name"))?.focus();
        schedule(300);
      });
    }, OG_HOLD);
  }
  async function ogUndo(m) {
    if (Date.now() < D.lockUntil || OG.get(m.t.key) !== m || m.undoing) return;
    m.undoing = true;
    const r = await hub.post(`${API}/ogmark`, { key: m.t.key, op: "undo" });
    m.undoing = false;
    if (r.error) { m.err = r.error; redrawTodo(); return; }
    OG.delete(m.t.key);
    redrawTodo();
    drawTodoBar();
    todoScroll?.querySelector(`.og-row[data-id="${CSS.escape(m.t.id)}"] .og-name`)?.focus();
    schedule(300);
  }
  function ogLeave(r, done) {   // as a ticked item: fades, then closes its gap
    if (!r || matchMedia("(prefers-reduced-motion: reduce)").matches) return done();
    const h = r.offsetHeight;
    r.style.overflow = "hidden";
    r.animate([{ opacity: 1, height: `${h}px` }, { opacity: 0, height: `${h}px`, offset: 0.45 },
      { opacity: 0, height: "0px", paddingTop: 0, paddingBottom: 0 }], { duration: 320, easing: "cubic-bezier(.2, 0, 0, 1)" })
      .finished.then(done, done);
  }
  function ogMarkedRow(m) {
    const t = m.t;
    const r = el("article", "og-row og-marked og-g-" + t.group);
    r.dataset.id = t.id;
    const name = el("span", "og-name");
    if (t.product) name.append(el("span", "og-tag", t.product));
    name.append(el("span", "og-what", t.title));
    const side = el("span", "og-meta");
    const undo = button(T.og_undo, "og-undo", () => { if (Date.now() >= D.lockUntil) ogUndo(m); });
    undo.setAttribute("aria-label", `${T.og_undo}: ${t.title}`);
    undo.addEventListener("mousedown", (e) => { if (e.detail > 1) e.preventDefault(); });
    side.append(undo);
    const st = el("p", "og-status");
    st.setAttribute("role", "status");
    st.append(el("b", "og-next", T.og_marked(m.op)));
    if (m.err) st.append(el("span", "og-sep", " · "), el("span", "og-mark-err", T.og_mark_failed(m.err)));
    else if (t.tell) st.append(el("span", "og-sep", " · "), el("span", "", t.src?.kind === "board" ? T.og_will_tell_board(t.tell) : T.og_will_tell(t.tell)));
    r.append(name, side, st);
    return r;
  }
  function withMarked(list, all) {   // the visible list with the marked rows in their places (the module may have dropped them)
    const out = list.filter((t) => !ogHidden(t)).map((t) => OG.get(t.key) || t);
    for (const m of OG.values()) {
      if (m.t.group !== all || out.includes(m)) continue;
      const i = m.after == null ? 0 : out.findIndex((x) => (x.t?.key ?? x.key) === m.after) + 1;
      out.splice(i > 0 || m.after == null ? i : out.length, 0, m);
    }
    return out;
  }
  // The release block (the track's "## Релиз …" section, ongoing.py `release`): over the groups, text only; no section — no block.
  // A comment on an item: the core's own field (hub.input: draft, Enter, voice) that sends through the module (/rcomment — the
  // module writes it to the item's session as the owner's words and keeps it under the item). The field is kept between
  // redraws (the cursor and the typed text stay), one per item.
  const relState = { open: new Set(), inputs: new Map(), status: new Map() };
  const rcAt = (ts) => {
    const d = new Date(ts * 1000);
    return d.toDateString() === new Date().toDateString() ? hm(ts)
      : `${d.toLocaleDateString(hub.locale || "ru", { day: "numeric", month: "short" })}, ${hm(ts)}`;
  };
  function rcClose(item, back) {
    relState.open.delete(item);
    redrawTodo();
    if (back) [...todoScroll.querySelectorAll(".rel-row")].find((x) => x.dataset.item === item)?.querySelector(".td-rc-btn")?.focus();
  }
  function rcAdded(item, c) {   // the comment under its item at once; the next read of the module replaces it with its own
    const row = D.data?.ongoing?.release?.rows?.find((r) => r.item === item);
    if (row && !(row.comments || []).some((x) => x.id === c.id)) row.comments = [...(row.comments || []), c];
    const row0 = [...todoScroll.querySelectorAll(".rel-row")].find((x) => x.dataset.item === item);
    const mine = !document.activeElement || document.activeElement === document.body || row0?.contains(document.activeElement);
    relState.open.delete(item);
    redrawTodo();
    if (mine) [...todoScroll.querySelectorAll(".rel-row")].find((x) => x.dataset.item === item)?.querySelector(".td-rc-btn")?.focus();   // the field is gone: the keyboard stays where it was
    schedule(800);
  }
  function rcField(r) {
    const item = r.item;
    let f = relState.inputs.get(item);
    if (!f) {
      f = hub.input({ to: r.to, key: `rc:${item}`, placeholder: T.rc_ph(r.to),
        send: async (body) => {
          if ((body.attachments || []).length) return { error: T.rc_files, receipt: "refused", client_id: body.client_id };
          relState.status.set(item, T.rc_sending);
          redrawTodo();
          const res = await hub.post(`${API}/rcomment`, { item, text: body.text, client_id: body.client_id });
          relState.status.delete(item);
          if (res.error) {   // no answer or the core silent: the same send may have gone — a retry keeps its id
            redrawTodo();
            return { error: res.error, receipt: [0, 504].includes(res.status) ? "unknown" : "refused", client_id: body.client_id };
          }
          rcAdded(item, res.data.comment);
          return { ok: true, receipt: "accepted", client_id: body.client_id };
        } });
      f.node.addEventListener("keydown", (e) => { if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); rcClose(item, true); } });
      f.to = r.to;
      relState.inputs.set(item, f);
    }
    if (f.to !== r.to) { f.to = r.to; f.set({ to: r.to, placeholder: T.rc_ph(r.to) }); }
    return f;
  }
  function relBlock(col, rel) {
    if (!rel || !(rel.rows || []).length) return;
    const sec = el("section", "td-group rel");
    sec.setAttribute("aria-label", rel.title);
    const h = el("h2", "td-gh");
    h.append(iconSpan("clock.svg"), el("span", "td-gh-t", rel.title));
    if (rel.updated) h.append(el("span", "rel-at", T.rel_updated(rel.updated)));
    sec.append(h);
    for (const r of rel.rows) {
      const row = el("article", "rel-row");
      row.dataset.item = r.item;
      row.dataset.id = "rc:" + r.item;
      const open = relState.open.has(r.item) && !!r.to;
      const top = el("p", "rel-top");
      const head = el("span", "td-rc-head");
      const add = button("", "quiet td-rc-btn", () => { if (open) return rcClose(r.item, true); relState.open.add(r.item); redrawTodo(); rcField(r).focus(); });
      add.append(iconSpan("comment.svg"));
      add.setAttribute("aria-label", `${T.rc_add}: ${r.item}`);
      add.setAttribute("aria-expanded", String(open));
      head.append(el("span", "rel-item", r.item));
      if (r.to) head.append(add);   // an older module (no route in the row) cannot take a comment: no action
      top.append(head);
      if (r.done) top.append(el("span", "rel-done", r.done));
      row.append(top);
      for (const [k, label] of [["block", T.rel_block], ["step", T.rel_step]]) {
        if (!r[k]) continue;
        const line = el("p", "rel-line rel-" + k);
        line.append(el("span", "rel-k", label), el("span", "rel-v", r[k]));
        row.append(line);
      }
      for (const c of r.comments || []) {   // the owner's own words, kept under the item with when and to whom
        const line = el("div", "rel-line td-rc-c");
        const v = el("span", "rel-v");
        v.append(el("span", "td-rc-text", c.text), el("span", "td-rc-meta", `${rcAt(c.at)} · ${T.rc_to(c.to)}`));
        line.append(el("span", "rel-k", T.rc_you), v);
        row.append(line);
      }
      if (open) {
        const box = el("div", "td-rc-field");
        box.append(rcField(r).node);
        const st = relState.status.get(r.item);
        if (st) { const s = el("p", "td-status", st); s.setAttribute("role", "status"); box.append(s); }
        row.append(box);
      }
      sec.append(row);
    }
    if ((rel.decisions || []).length) {
      const d = el("div", "rel-dec");
      d.append(el("h3", "rel-dec-h", T.rel_decide));
      const ul = el("ul", "rel-dec-l");
      for (const x of rel.decisions) ul.append(el("li", "", x));
      d.append(ul);
      sec.append(d);
    }
    col.append(sec);
  }
  function ongoingView(col, og) {
    if (!og) { col.append(errorBox(T.og_old, load, T.og_err)); return; }
    const tasks = og.tasks || [];
    if (og.error) {   // one line at the column's start, as the empty state: the boards' tasks stay in view below it
      const box = el("div", "td-empty-line td-empty-err og-err");
      box.setAttribute("role", "alert");
      const mark = el("span", "td-empty-mark");
      mark.append(iconSpan("error.svg"));
      const txt = el("div", "td-empty-txt");
      txt.append(el("p", "td-empty-title", T.og_err), el("p", "td-empty-sub", T.og_err_sub(og.error, tasks.length > 0)));
      box.append(mark, txt, button(T.retry, "quiet og-retry", load));
      col.append(box);
    }
    relBlock(col, og.release);
    if (!og.error && !tasks.some((t) => !ogHidden(t)) && !OG.size) { col.append(emptyLine(T.og_empty, T.og_empty_sub, "calm")); return; }
    for (const [g, icon] of OG_GROUPS) {
      const list = withMarked(tasks.filter((t) => t.group === g), g);
      if (!list.length) continue;
      const n = list.filter((x) => !x.t).length;
      const sec = el("section", "td-group og-group og-g-" + g);
      sec.setAttribute("aria-label", T.og[g]);
      const h = el("h2", "td-gh");
      h.dataset.id = "og:" + g;
      h.append(iconSpan(icon), el("span", "td-gh-t", T.og[g]), el("span", "td-gh-n", String(n)));
      // the agents' own work is folded: it does not wait for anybody, it is there to look at
      const fold = g === "agents";
      if (fold) {
        const b = button(todoState.agentsOpen ? T.og_hide : T.og_show, "quiet td-gh-all og-fold",
          () => { todoState.agentsOpen = !todoState.agentsOpen; redrawTodo(); });
        b.setAttribute("aria-expanded", String(todoState.agentsOpen));
        h.append(b);
      }
      sec.append(h);
      if (!fold || todoState.agentsOpen) for (const t of list) sec.append(t.t ? ogMarkedRow(t) : ogRow(t));
      col.append(sec);
    }
    if (og.updated) col.append(el("p", "og-foot", T.og_updated(og.updated)));
  }
  function section(title, n) {
    const s = el("h2", "td-sec", n == null ? title : `${title} · ${n}`);
    return s;
  }

  // the view: a header of its own (the same node, redrawn in place) over a scrolling column
  let todoRoot = null, todoBar = null, todoScroll = null;
  function todoShell(root) {
    todoRoot = root;
    if (root.querySelector(":scope > .td-shell")) return;
    const shell = el("div", "td-shell");
    todoBar = el("div", "td-head-host");
    todoScroll = el("div", "td-scroll");
    shell.append(todoBar, todoScroll);
    root.replaceChildren(shell);
    drawTodoBar();
  }
  function drawTodoBar() {
    if (!todoBar) return;
    const c = counts();
    const keep = todoBar.contains(document.activeElement) ? [...todoBar.querySelectorAll("button")].indexOf(document.activeElement) : -1;
    const og = D.data?.ongoing;   // the marked ones leave the count at once, before the module's next answer
    const ogN = og ? Math.max(0, (og.tracked ?? og.total ?? 0) - (og.tasks || []).filter((t) => t.src?.kind === "track" && (OG.has(t.key) || ogHidden(t))).length) : 0;
    const cnt = (n) => (n ? n : null);   // a zero says nothing
    const tabs = [["now", T.tab_now, T.tab_now_s, cnt(c.now)], ["ongoing", T.tab_ongoing, T.tab_ongoing_s, cnt(ogN)], ["later", T.tab_later, T.tab_later_s, cnt(c.later)],
      ["done", T.tab_done, null, cnt(D.data?.done?.length ?? 0)]];
    todoBar.replaceChildren(head(T.todo, "", seg(tabs,
      todoState.tab, (id) => { todoState.tab = id; drawTodoBar(); redrawTodo(); })));
    if (keep >= 0) todoBar.querySelectorAll("button")[keep]?.focus();
  }
  function redrawTodo() {
    if (!todoRoot || !todoScroll) return;
    // keep the focus where it was: the same control of the same item after the redraw. Taken before the new column is
    // built: a field kept between redraws (hub.input) moves into it while it is built, and the focus is gone with the move
    const a = document.activeElement, ar = todoScroll.contains(a) ? a.closest(".td-row, .og-row, .td-gh, .rel-row") : null;
    const keep = ar?.dataset.id ? [ar.dataset.id, [...ar.querySelectorAll("button,textarea")].indexOf(a),
      a.tagName === "TEXTAREA" ? [a.selectionStart, a.selectionEnd] : null] : null;
    const col = el("div", "td-col");
    const d = D.data;
    if (!d && D.error) col.append(errorBox(D.error, load));
    else if (!d) col.append(skeleton());
    else if (todoState.tab === "now") {
      const now = withTicked(d.now.filter(visible), "now"), rev = withTicked(d.review.filter(visible), "review");
      if (!now.length && !rev.length) col.append(emptyLine(T.empty_now, T.empty_now_sub));
      else groups(col, [...now, ...rev]);   // by kind: the group says the verb (owner 10.11, variant C)
      if (d.progress.length) {
        col.append(section(T.sec_progress, d.progress.length));
        for (const p of d.progress) col.append(progRow(p));
      }
    } else if (todoState.tab === "ongoing") {
      ongoingView(col, d.ongoing);
    } else if (todoState.tab === "later") {
      if (!d.later.length) col.append(emptyLine(T.empty_later, T.empty_later_sub, "calm"));
      for (const it of d.later) col.append(row(it, "later"));
    } else {
      if (!d.done.length) col.append(emptyLine(T.empty_done, T.empty_done_sub, "calm"));
      for (const it of d.done) col.append(row(it, "done"));
    }
    todoScroll.replaceChildren(col);
    if (keep) {
      const r = [...todoScroll.querySelectorAll(".td-row, .og-row, .td-gh, .rel-row")].find((x) => x.dataset.id === keep[0]);
      const ctl = r ? [...r.querySelectorAll("button,textarea")][keep[1]] : null;
      (ctl || r?.querySelector(".td-check, .og-name"))?.focus();
      if (ctl && keep[2]) ctl.setSelectionRange?.(...keep[2]);   // the caret stays where it was in a field
    }
  }

  // ---------- "Questions" ----------
  // The list over the whole view; an open answer is a panel on the right for the full height, as a .md file opens beside a
  // session (md-panel): its own header (title, who answered, star, archive, close), the answer, the field to write more.
  // On a narrow view the panel covers the list
  const qState = { box: "inbox", sel: null, bodies: new Map(), wide: true, inputs: new Map(), panelKey: "" };
  let qRoot = null, qBar = null, qScroll = null, qMain = null, qShell = null;
  const inBox = (q) => qState.box === "archive" ? q.archived : qState.box === "starred" ? qStar(q) : !q.archived;
  // the star of an answer is the ⭐ reaction on its row in the chat (the same mark as there); an answer without a known row has none
  const qStar = (q) => q.said != null && isFav(q.said);
  function qShellOf(root) {
    qRoot = root;
    if (root.querySelector(":scope > .td-qshell")) return;
    qShell = el("div", "td-qshell");
    qMain = el("div", "td-qmain");
    qBar = el("div", "td-head-host");
    qScroll = el("div", "td-scroll");
    qMain.append(qBar, qScroll);
    qShell.append(qMain);
    root.replaceChildren(qShell);
    qState.panelKey = "";
    drawQBar();
  }
  function drawQBar() {
    if (!qBar) return;
    const c = counts();
    const keep = qBar.contains(document.activeElement) ? [...qBar.querySelectorAll("button")].indexOf(document.activeElement) : -1;
    qBar.replaceChildren(head(T.questions, c.unread ? T.unread(c.unread) : "", seg([["inbox", T.inbox, T.inbox_s], ["starred", T.starred, T.starred_s], ["archive", T.archive]], qState.box,
      (id) => { qState.box = id; if (qState.sel) closeQ(); drawQBar(); redrawQ(); })));
    if (keep >= 0) qBar.querySelectorAll("button")[keep]?.focus();
  }
  // an open answer is in the address (#/x/questions?id=mN): the system "back" closes it, a reload keeps it
  function pickQ(q) { qState.pushed = true; qState.from = q.id; hub.go("questions", { id: q.id }); }
  function closeQ() {
    const from = qState.sel;
    if (qState.pushed && /^#\/x\/questions\?/.test(location.hash)) { qState.pushed = false; history.back(); }
    else {
      qState.sel = null;
      if (/^#\/x\/questions\?/.test(location.hash)) hub.go("questions"); else redrawQ();
    }
    // the focus goes back to the row the answer was opened from
    requestAnimationFrame(() => qScroll?.querySelector(`.td-q[data-id="${CSS.escape(from || "")}"]`)?.focus());
  }
  async function openQ(q) {
    qState.sel = q.id;
    redrawQ();
    if (q.unread) hub.post("/api/seen", { session: q.who, seq: q.seq }).then(() => schedule(500));
    if (!qState.bodies.has(q.id)) {
      const r = await getJSON(`/q/${encodeURIComponent(q.id)}`);
      qState.bodies.set(q.id, r.error ? { error: r.error } : r.data);
      redrawQ();
    }
    qShell?.querySelector(".td-ph-title")?.focus();
  }
  async function qmark(q, op) {
    const r = await hub.post(`${API}/qmark`, { id: q.id, op });
    if (r.error && hub.capabilities?.banner) hub.banner(r.error);
    await load();
  }
  function qRow(q) {
    const r = el("button", "td-q" + (q.unread ? " unread" : "") + (qState.sel === q.id ? " on" : ""));
    r.type = "button";
    r.dataset.id = q.id;
    r.setAttribute("aria-current", String(qState.sel === q.id));
    const top = el("span", "td-q-top");
    top.append(el("span", "td-q-who", who(q.who)), el("span", "td-q-at", ago(q.ts)));
    const marks = el("span", "td-q-marks");
    if (q.unread) { const d = el("span", "td-dot"); d.setAttribute("aria-label", "•"); marks.append(d); }
    if (qStar(q)) marks.append(iconSpan("star-filled.svg", "td-star on"));
    r.append(top, el("span", "td-q-title", q.title), el("span", "td-q-q", `«${q.q}»`), marks);
    r.addEventListener("click", () => pickQ(q));
    return r;
  }
  // the answer is drawn by the feed's own markdown (tables, numbered lists, code, file:// links that open the file);
  // the small one below is only for a page without it
  let coreMd = null;
  import("/static/js/markdown.js").then((m) => { if (typeof m.md === "function") { coreMd = m; redrawQ(); } }).catch(() => {});
  function answerBody(text, session) {
    if (!coreMd) return md(text);
    try {
      const box = el("div", "td-md td-md-core");
      const node = coreMd.md(text);
      box.append(typeof coreMd.linkAbsPaths === "function" ? coreMd.linkAbsPaths(node, session) || node : node);
      return box;
    } catch { return md(text); }
  }
  function md(text) {
    // minimal markdown: paragraphs, lists, **bold**, `code`, [links](url), bare urls; everything escaped first
    const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    const inline = (s) => esc(s)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
      .replace(/\[([^\]]+)\]\(((?:https?|file):\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>')
      .replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, '$1<a href="$2" target="_blank" rel="noopener">$2</a>');
    const box = el("div", "td-md");
    let html = "", list = null;
    for (const raw of text.split("\n")) {
      const line = raw.trimEnd();
      const li = line.match(/^\s*(?:[-*•]|\d+[.)])\s+(.*)$/);
      if (li) { if (!list) { html += "<ul>"; list = true; } html += `<li>${inline(li[1])}</li>`; continue; }
      if (list) { html += "</ul>"; list = null; }
      if (/^```/.test(line)) continue;
      if (!line.trim()) continue;
      const hd = line.match(/^#{1,6}\s+(.*)$/);
      html += hd ? `<p><b>${inline(hd[1])}</b></p>` : `<p>${inline(line)}</p>`;
    }
    if (list) html += "</ul>";
    box.innerHTML = html;
    return box;
  }
  function filesOf(a) {
    const box = el("div", "td-files");
    for (const f of a.files || []) {
      const name = f.path.split("/").pop();
      const link = el("a", "td-file");
      link.href = "/api/file?path=" + encodeURIComponent(f.path);
      link.target = "_blank";
      link.rel = "noopener";
      link.title = f.caption || name;
      if (/\.(png|jpe?g|gif|webp|svg)$/i.test(name)) {
        const img = el("img", "td-file-img");
        img.src = link.href;
        img.alt = f.caption || name;
        img.loading = "lazy";
        link.append(img);
        link.classList.add("pic");
      } else link.append(el("span", "td-file-name", name));
      box.append(link);
    }
    return box;
  }
  function iconBtn(file, label, onClick, cls = "") {
    const b = button("", "quiet td-ib " + cls, onClick);
    b.append(iconSpan(file));
    b.setAttribute("aria-label", label);
    b.title = label;
    return b;
  }
  function panel(q) {
    const box = el("section", "td-panel");
    box.setAttribute("aria-label", q.title);
    const head = el("div", "td-ph");
    const titles = el("div", "td-ph-titles");
    const h = el("h3", "td-ph-title", q.title);
    h.tabIndex = -1;
    const by = el("p", "td-ph-sub");
    const link = el("a", "td-link", T.open_thread);
    link.href = `#/s/${encodeURIComponent(q.who)}`;
    by.append(document.createTextNode(T.answered(who(q.who), hm(q.ts)) + " · "), link);
    titles.append(h, by);
    const acts = el("div", "td-ph-acts");
    const on = qStar(q);
    const star = q.said == null ? null : iconBtn(on ? "star-filled.svg" : "star.svg", on ? T.fav_remove : T.fav_add,
      () => toggleFav({ session: q.who, target: q.said, text: qState.bodies.get(q.id)?.body || q.title }), on ? "td-star on" : "");
    star?.setAttribute("aria-pressed", String(on));
    const arch = iconBtn("archive.svg", q.archived ? T.from_archive : T.to_archive, () => {
      qmark(q, q.archived ? "unarchive" : "archive");
      if (!q.archived && qState.box === "inbox") closeQ();
    });
    acts.append(...(star ? [star] : []), arch, iconBtn("close.svg", `${T.close} (Esc)`, closeQ));
    head.append(titles, acts);
    const body = el("div", "td-pbody");
    const full = qState.bodies.get(q.id);
    body.append(el("blockquote", "td-asked", `${T.you_asked(hm(q.q_ts))}: «${full?.q || q.q}»`));
    if (!full) body.append(skeleton(3));
    else if (full.error) body.append(errorBox(full.error, () => { qState.bodies.delete(q.id); openQ(q); }));
    else {
      body.append(answerBody(full.body, q.who));
      if (full.cut) body.append(el("p", "td-note", T.cut));
      if (full.files?.length) body.append(filesOf(full));
    }
    let f = qState.inputs.get(q.id);
    if (!f) {
      f = hub.input({ to: q.who, key: `todo:q:${q.id}`, placeholder: T.write_more(T.to_whom(q.who, isHub(q.who))) });
      qState.inputs.set(q.id, f);
    }
    const foot = el("div", "td-pfoot");
    foot.append(f.node);
    box.append(head, body, foot);
    box.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !e.target.closest?.("textarea, input, .composer") && !document.querySelector("dialog[open]")) {
        e.preventDefault(); e.stopPropagation(); closeQ();
      }
    });
    return box;
  }
  function redrawQ() {
    if (!qRoot || !qScroll) return;
    qState.wide = qRoot.clientWidth >= 760 || !qRoot.clientWidth && window.innerWidth >= 900;
    const d = D.data;
    const rows = d ? d.questions.filter(inBox) : [];
    const sel = rows.find((q) => q.id === qState.sel) || null;
    // the list
    const col = el("div", "td-col td-col-q");
    if (!d && D.error) col.append(errorBox(D.error, load));
    else if (!d) col.append(skeleton(6));
    else if (!rows.length) {
      const [a, b] = qState.box === "archive" ? [T.empty_archive, T.empty_archive_sub]
        : qState.box === "starred" ? [T.empty_starred, T.empty_starred_sub] : [T.empty_inbox, T.empty_inbox_sub];
      col.append(emptyBox(a, b, "calm"));
    } else {
      const list = el("nav", "td-list");
      list.setAttribute("aria-label", T.questions);
      for (const q of rows) list.append(qRow(q));
      col.append(list);
    }
    const keepScroll = qScroll.scrollTop;
    const a = document.activeElement;
    const keepRow = a?.classList?.contains("td-q") && qScroll.contains(a) ? a.dataset.id : null;
    qScroll.replaceChildren(col);
    qScroll.scrollTop = keepScroll;
    if (keepRow) qScroll.querySelector(`.td-q[data-id="${CSS.escape(keepRow)}"]`)?.focus();
    // the panel: rebuilt only when what it shows changed, so the field keeps its focus and caret
    const full = sel && qState.bodies.get(sel.id);
    const key = sel ? [sel.id, qStar(sel), sel.archived, full ? (full.error ? "e" : "ok") : "…", !!coreMd].join("|") : "";
    const old = qShell.querySelector(":scope > .td-panel");
    if (key !== qState.panelKey || !!old !== !!sel) {
      qState.panelKey = key;
      if (sel) { const p = panel(sel); if (old) old.replaceWith(p); else qShell.append(p); } else old?.remove();
    }
    qShell.classList.toggle("open", !!sel);
    qShell.classList.toggle("wide", qState.wide);
  }


  // ---------- favourites ----------
  // A favourite is the owner's ⭐ reaction: the core keeps it on the row and tells the session quietly with his next message;
  // the module lists them (D.data.favs). One mark: the star in "Questions" is the same reaction on the answer's row.
  // On a message the star stands next to the core's "Reply", in its look: shown on hover and from the keyboard, always when set.
  const FAV = "⭐";
  const favs = () => (D.data?.favs || []);
  const badges = () => (hub.snapshot()?.reactions || {}).badges;
  const want = new Map();   // target → {on, at}: what the owner just clicked, until the core's badge says the same
  const flight = new Set();
  function isFav(target) {
    const t = String(target), w = want.get(t), b = badges();
    if (w) return w.on;
    return b ? b[t] === FAV : favs().some((f) => f.target === t);
  }
  async function setFav(session, target, on, quote) {
    const r = await hub.post("/api/react", { session, target: String(target), emoji: on ? FAV : "", quote: (quote || "").slice(0, 1000) });
    if (r?.error) { if (hub.capabilities?.banner) hub.banner(`${T.fav_failed}: ${r.error}`); return false; }
    schedule(400);
    return true;
  }
  // a click flips what the owner sees at once; requests go one at a time per message and the last click wins, so fast
  // clicks leave one reaction (or none), never a pile
  async function toggleFav(m) {
    const t = String(m.target), text = m.text;   // read now: the redraw below may take the row off the page
    want.set(t, { on: !isFav(t), at: Date.now() });
    redrawAll();
    if (flight.has(t)) return;
    flight.add(t);
    try {
      for (let sent = null; want.get(t) && want.get(t).on !== sent;) {
        sent = want.get(t).on;
        if (!await setFav(m.session, t, sent, text)) { want.delete(t); break; }
      }
    } finally { flight.delete(t); }
    if (want.has(t)) want.get(t).at = Date.now();
    redrawAll();
  }
  const settle = () => {   // the core's badge caught up (or it is long past): its word again
    const b = badges() || {};
    for (const [t, w] of want) if (!flight.has(t) && ((b[t] === FAV) === w.on || Date.now() - w.at > 8000)) want.delete(t);
  };
  // which message a feed row is: the session's line (its event number) or the owner's own mN — from the row key
  const curName = () => decodeURIComponent((location.hash.match(/^#\/s\/([^?/]+)/) || [])[1] || "") || hubName();
  // The text (the quote sent with the star) is read only when it is asked for — on a click: innerText makes the browser lay
  // the page out, and reading it for every row on every redraw, between the stars' own edits, cost seconds on a long feed
  function msgOf(row) {
    // the owner's message the page shows before the core has it (core outgoing.js): no number yet, nothing to star —
    // the core's row that takes its place gets the star
    if (row?.classList?.contains("outgoing")) return null;
    const key = row?.dataset?.key || "", q = row?.__quote;
    const own = key.match(/^\d+in(m\d+)$/);
    if (own && row.classList.contains("mine")) return { session: curName(), target: own[1], mine: true, get text() { return (row.querySelector(".md") || row.querySelector(":scope > .b") || row).innerText.trim(); } };
    if (q?.react?.target) return { session: q.react.session, target: String(q.react.target), get text() { return q.whole || row.innerText.trim(); } };
    // any other line of the feed (another session's reply, a notification, a reminder, the core's records, a file): the
    // event number at the head of its key; the core takes a reaction on any number of this chat's feed
    const seq = key.match(/^(\d+)(\D+)/);   // not a step of the work (a tool call in "Detailed"): it is no message
    if (!seq || seq[2].startsWith("tool") || !row.querySelector(":scope > .b")) return null;
    return { session: curName(), target: seq[1], get text() { return q?.whole || rowText(row); } };
  }
  // what the line says, without its head (name, "replied to your message", time, "Reply")
  function rowText(row) {
    const b = row.querySelector(":scope > .b"), md = b.querySelectorAll(".md");
    if (md.length) return [...md].map((m) => m.innerText.trim()).filter(Boolean).join("\n\n");
    const c = b.cloneNode(true);
    c.querySelectorAll(".meta, .byline, .reply-btn, .td-msg-star, .reactions, button").forEach((n) => n.remove());
    return (c.innerText || c.textContent || "").trim();
  }

  // the star on a feed row. The core builds the rows anew on each redraw: the star is put back in the same microtask
  // (a MutationObserver), before the frame is drawn. It takes no room (the theme places it like "Reply"), so the reading
  // position does not move; the core's own ⭐ badge under the message is hidden — the star is the mark — and the rows above
  // the reading place keep their screen position while it goes
  function starBtn(row, m) {
    const b = el("button", "td-msg-star");
    b.type = "button";
    b.append(iconSpan("star.svg", "off"), iconSpan("star-filled.svg", "onn"));
    b.addEventListener("click", (e) => { e.stopPropagation(); toggleFav(msgOf(row) || m); });
    row.__tdStar = b;
    return b;
  }
  function paintStar(row) {
    const m = msgOf(row);
    if (!m) return null;
    let b = row.__tdStar;
    if (!b || !b.isConnected || !row.contains(b)) {
      b = starBtn(row, m);
      // next to "Reply" where the line has one (it may sit in the head of another session's reply); a line without it
      // gets the star in the place "Reply" takes on the others
      const reply = row.querySelector(":scope > .b > .reply-btn, :scope > .b > .reply-box > .meta > .reply-btn");
      if (reply) reply.after(b);
      else row.querySelector(":scope > .b").append(b);
    }
    const solo = !m.mine && !row.querySelector(":scope > .b > .reply-btn, :scope > .b > .reply-box > .meta > .reply-btn");
    if (b.classList.contains("solo") !== solo) b.classList.toggle("solo", solo);
    const on = isFav(m.target);
    if (b.classList.contains("on") !== on) b.classList.toggle("on", on);
    const label = on ? T.fav_remove : T.fav_add;
    if (b.title !== label) { b.title = label; b.setAttribute("aria-label", label); b.setAttribute("aria-pressed", String(on)); }
    if (lit && lit.key === row.dataset.key && Date.now() < lit.until) {
      if (!row.classList.contains("td-fav-lit")) { row.style.animationDelay = `-${Date.now() - lit.at}ms`; row.classList.add("td-fav-lit"); }
    } else if (row.classList.contains("td-fav-lit")) { row.classList.remove("td-fav-lit"); row.style.animationDelay = ""; }
    // the core's chip shows the same ⭐ — one mark is enough; another emoji stays (it replaced the star)
    const box = row.querySelector(":scope > .b > .reactions");
    if (box) box.classList.toggle("td-rx-star", on && (badges() || {})[m.target] === FAV && box.children.length === 1);
    return b;
  }
  let lit = null;   // {key, at, until}: the row opened from "Favourites" is lit for a moment
  function paintStars() {
    settle();
    const feed = document.querySelector("main .feed");
    if (!feed) return;
    // the core's "Reaction" stands next to "Reply" and the star goes past it — unless the reactions plugin hides it (display: none);
    // CSS cannot tell, so the page's class says it, once per pass
    const rx = feed.querySelector(".row:not(.mine) > .b > .react-add");
    if (rx) document.documentElement.classList.toggle("td-rx", getComputedStyle(rx).display !== "none");
    // where the reader is: the first row in sight keeps its place on the screen if a hidden chip above changes heights
    const rows = feed.querySelectorAll(".row[data-key]");
    const top = feed.getBoundingClientRect().top;
    let anchor = null, y0 = 0;
    for (const r of rows) { const rr = r.getBoundingClientRect(); if (rr.bottom > top) { anchor = r; y0 = rr.top; break; } }
    for (const r of rows) paintStar(r);
    if (anchor && anchor.isConnected) { const dy = anchor.getBoundingClientRect().top - y0; if (Math.abs(dy) > 0.5) feed.scrollTop += dy; }
  }
  const feedHost = document.querySelector("main") || document.body;
  new MutationObserver((recs) => {
    for (const r of recs) for (const n of r.addedNodes) {
      if (n.nodeType === 1 && (n.classList.contains("row") || n.classList.contains("feed") || n.classList.contains("feed-inner") || n.querySelector?.(".row"))) { paintStars(); return; }
    }
  }).observe(feedHost, { childList: true, subtree: true });

  // a long press / right click on a message: "Star" / "Unstar" in the row's menu too (a phone has no hover)
  let lastCtx = null;
  document.addEventListener("contextmenu", (e) => { lastCtx = e.target.closest?.(".feed .row") || null; }, true);
  new MutationObserver((recs) => {
    for (const r of recs) for (const n of r.addedNodes) {
      if (!(n instanceof HTMLElement) || !n.classList.contains("ctx-menu")) continue;
      const m = lastCtx && msgOf(lastCtx), items = n.querySelector(".cm-items");
      if (!m || !items) continue;
      const on = isFav(m.target);
      const b = el("button", "cm-item td-cm-fav");
      b.type = "button";
      b.setAttribute("role", "menuitem");
      b.append(iconSpan(on ? "star-filled.svg" : "star.svg"), el("span", "", on ? T.fav_remove : T.fav_add));
      b.addEventListener("click", () => {
        n.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));   // the core's own close
        toggleFav(m);
      });
      items.prepend(b);
    }
  }).observe(document.body, { childList: true });

  // the list
  let favRoot = null, favBar = null, favScroll = null;
  function favRow(f) {
    const r = el("div", "td-q td-fav" + (f.gone ? " gone" : ""));
    r.tabIndex = 0;
    r.setAttribute("role", "link");
    r.dataset.target = f.target;
    const top = el("span", "td-q-top");
    top.append(el("span", "td-q-who", f.mine ? T.fav_to(who(f.who)) : who(f.who)), el("span", "td-q-at", ago(f.ts) + (f.gone ? ` · ${T.fav_gone}` : "")));
    const star = iconBtn("star-filled.svg", T.fav_remove, (e) => { e.stopPropagation(); hideFav(f.target); toggleFav({ session: f.who, target: f.target, text: "" }); }, "td-star on td-fav-star");
    star.setAttribute("aria-pressed", "true");
    r.append(top, el("span", "td-q-title", f.title), el("span", "td-q-q td-fav-head", f.head), star);
    const go = () => openFav(f);
    r.addEventListener("click", go);
    r.addEventListener("keydown", (e) => { if ((e.key === "Enter" || e.key === " ") && e.target === r) { e.preventDefault(); go(); } });
    return r;
  }
  const favHidden = new Set();
  function hideFav(t) { favHidden.add(t); redrawFav(); setTimeout(() => { favHidden.delete(t); }, 8000); }
  // the chat opens at the message: the feed is searched for its row; a message older than the loaded part is reached by
  // the page's own "Show earlier" (it keeps the reader's place while the past comes, page by page). Found — the row goes
  // to the middle of the feed, as when the owner scrolled there (a wheel step up tells the page so: it lets go of the
  // bottom and of the "New" line), and is held there for a moment against the page's own redraws; then it is lit. A new
  // click, another chat opened, or the owner's own scroll ends the search
  let jumpRun = 0;
  const FIND_MS = 45000, HOLD_MS = 2500, LIT_MS = 2000;
  const nap = (ms) => new Promise((ok) => setTimeout(ok, ms));
  const keySeq = (r) => parseInt(r.dataset.key, 10);
  async function openFav(f) {
    if (f.gone) return;
    const run = ++jumpRun, name = f.who, hash = "#/s/" + encodeURIComponent(name), target = String(f.target);
    const at = (r) => (f.mine ? r.classList.contains("mine") && r.dataset.key.endsWith("in" + target) : msgOf(r)?.target === target);
    const seq = parseInt(f.mine ? target.slice(1) : target, 10);   // the owner's mN is the number of its event too
    let took = false;   // the owner scrolled the feed himself: the search stops, his place stays
    const mine = (e) => { if (e.isTrusted && e.target.closest?.("main .feed")) took = true; };
    const evs = ["wheel", "touchmove", "keydown", "pointerdown"];
    for (const e of evs) document.addEventListener(e, mine, { capture: true, passive: true });
    const alive = () => run === jumpRun && location.hash === hash && !took;
    if (location.hash !== hash) location.hash = hash;
    const note = seekNote(alive);
    try {
      const row = await findRow(name, at, seq, alive);
      note.stop();
      if (!row) {
        if (alive() && hub.capabilities?.banner) hub.banner(T.fav_lost);
        return;
      }
      const key = row.dataset.key;
      lit = { key, at: Date.now(), until: Date.now() + LIT_MS };
      land(row);
      paintStars();
      setTimeout(paintStars, LIT_MS + 100);
      // held in the middle while the page settles (a late redraw, pictures loading, the "New" line): back to it if it left the window
      for (const end = Date.now() + HOLD_MS; Date.now() < end && alive();) {
        await nap(100);
        const r = [...document.querySelectorAll("main .feed .row[data-key]")].find((x) => x.dataset.key === key);
        if (r && !inView(r)) land(r);
      }
    } finally {
      note.stop();
      for (const e of evs) document.removeEventListener(e, mine, { capture: true });
    }
  }
  // while the past is being loaded: a quiet line over the top of the feed with the seconds gone, from 400 ms on (a quick
  // find shows nothing); it sits on the body — the page clears unknown children of main on each redraw
  function seekNote(alive) {
    const t0 = performance.now();
    let n = null;
    const tick = () => {
      if (!alive()) return stop();
      const f = document.querySelector("main .feed:not(.boards-body)");
      if (!f) return;   // the chat is not drawn yet: nothing to stand over
      if (!n) { n = el("div", "td-fav-seek"); n.setAttribute("role", "status"); document.body.append(n); }
      const sec = Math.floor((performance.now() - t0) / 1000), text = T.fav_seek(sec);
      if (n.textContent !== text) n.textContent = text;
      const b = f.getBoundingClientRect();
      n.style.top = `${b.top + 12}px`;
      n.style.left = `${b.left + b.width / 2}px`;
    };
    const timer = setInterval(tick, 250), first = setTimeout(tick, 400);
    function stop() { clearInterval(timer); clearTimeout(first); n?.remove(); n = null; }
    return { stop };
  }
  function inView(r) {
    const f = r.closest(".feed"), a = r.getBoundingClientRect(), b = f.getBoundingClientRect();
    return a.bottom > b.top + 24 && a.top < b.bottom - 24;
  }
  function land(r) {
    const f = r.closest(".feed");
    f.dispatchEvent(new WheelEvent("wheel", { deltaY: -1 }));   // the page's sign of "the reader went up": no pull to the bottom
    const a = r.getBoundingClientRect(), b = f.getBoundingClientRect();
    f.scrollTop += a.top - b.top - Math.max(0, (f.clientHeight - a.height) / 2);
  }
  // the row of the message in the open feed; not there — the page loads the past by its "Show earlier" until the row
  // comes, the history ends (the button is gone and the feed's top stays), or the deadline. A message folded away in the
  // "Brief" feed (no row of its own) — the nearest row after it, once the feed reaches back past its number
  async function findRow(name, at, seq, alive) {
    const end = Date.now() + FIND_MS;
    let top = null, still = Date.now();
    while (alive() && Date.now() < end) {
      const main = document.querySelector("main");
      if (main?.dataset.for !== name) { await nap(100); continue; }   // the page has not drawn this chat yet: the feed is still the previous one
      const f = main.querySelector(".feed:not(.boards-body)"), rows = f ? [...f.querySelectorAll(".row[data-key]")] : [];
      const row = rows.find(at);
      if (row) return row;
      const first = rows.length ? Math.min(...rows.map(keySeq).filter(Number.isFinite)) : null;
      if (first != null && first < seq) return rows.filter((r) => keySeq(r) > seq).sort((x, y) => keySeq(x) - keySeq(y))[0] || null;
      if (first !== top) { top = first; still = Date.now(); }
      const older = f?.querySelector(":scope > .feed-inner > .row.older");
      const more = older && !older.hidden && older.querySelector("button");
      const loading = !f || f.querySelector(".feed-loading, .feed-wait") || (!rows.length && !older);
      if (more) { more.click(); await nap(250); continue; }
      // no button: the page is loading the past ("Searching earlier…") or the history is over; over — the top stands still
      if (!loading && (older?.hidden || Date.now() - still > 8000)) return null;
      await nap(150);
    }
    return null;
  }
  function favList(cls = "") {
    const col = el("div", "td-col td-col-q " + cls);
    const rows = favs().filter((f) => !favHidden.has(f.target) && isFav(f.target));
    if (!D.data && D.error) col.append(errorBox(D.error, load, T.fav_err));
    else if (!D.data) col.append(skeleton(5));
    else if (!rows.length) col.append(emptyBox(T.fav_empty, T.fav_empty_sub, "calm"));
    else {
      const list = el("nav", "td-list");
      list.setAttribute("aria-label", T.fav);
      for (const f of rows) list.append(favRow(f));
      col.append(list);
    }
    return col;
  }
  function drawFavBar() {
    if (!favBar) return;
    const n = favs().length;
    favBar.replaceChildren(head(T.fav, n ? T.fav_n(n) : "", el("span")));
  }
  function redrawFav() {
    if (!favScroll) return;
    const keep = favScroll.scrollTop;
    favScroll.replaceChildren(favList());
    favScroll.scrollTop = keep;
  }
  const favView = {
    id: "favorites", title: T.fav, icon: "star.svg", full: true,
    render(root, snap) {
      onSnap(snap);
      root.classList.add("td-view", "td-view-fav");
      if (!root.querySelector(":scope > .td-qshell")) {
        favRoot = root;
        const shell = el("div", "td-qshell"), main = el("div", "td-qmain");
        favBar = el("div", "td-head-host"); favScroll = el("div", "td-scroll");
        main.append(favBar, favScroll); shell.append(main); root.replaceChildren(shell);
        drawFavBar(); redrawFav();
      }
    },
    show() { load(); drawFavBar(); redrawFav(); },
  };

  // ---------- registration ----------
  function redrawAll() {
    paintStars();
    redrawFav();
    drawFavBar();
    redrawTodo();
    redrawQ();
    drawTodoBar();
    drawQBar();
    drawTiles();
    syncViews();
  }
  listeners.add(redrawAll);
  const Q = { on: false };   // the "Questions" switch, see askQ below
  let lastSub = "";
  function syncViews() {
    const c = counts();
    const sub = `${c.now}:${c.unread}`;
    if (sub === lastSub) return;
    lastSub = sub;
    hub.addView({ ...todoView, subtitle: c.now ? T.waits_you(c.now) : T.tab_now });
    if (Q.on) hub.addView({ ...qView, subtitle: c.unread ? T.unread(c.unread) : T.inbox });
  }
  // full: the view draws its own header and the "Questions" panel; the page gives it the whole area without padding
  const todoView = {
    id: "todo", title: T.todo, icon: "checked-checkbox.svg", full: true,
    render(root, snap) { onSnap(snap); root.classList.add("td-view"); const fresh = !root.querySelector(":scope > .td-shell"); todoShell(root); if (fresh) redrawTodo(); },
    show(root) { todoShell(root); load(); drawTodoBar(); redrawTodo(); },
    hide() { document.querySelector(".td-menu")?.remove(); },
  };
  let ro = null;
  const qView = {
    id: "questions", title: T.questions, icon: "question-mark.svg", full: true,
    render(root, snap) {
      onSnap(snap);
      root.classList.add("td-view", "td-view-q");
      const fresh = !root.querySelector(":scope > .td-qshell");
      qShellOf(root);
      if (!ro && window.ResizeObserver) { ro = new ResizeObserver(() => { if ((root.clientWidth >= 760) !== qState.wide) redrawQ(); }); ro.observe(root); }
      if (fresh) redrawQ();
    },
    show(root) { qShellOf(root); load(); drawQBar(); redrawQ(); },
    open(root, params) {
      qState.want = params?.id || null;
      if (qState.want) openWanted();
      else if (qState.sel) { qState.sel = null; qState.pushed = false; redrawQ(); }
    },
  };
  function openWanted() {   // an answer named in the address, once the list has it
    const q = qState.want && D.data?.questions.find((x) => x.id === qState.want);
    if (!q) return;
    qState.want = null;
    if (q.archived) qState.box = "archive";
    openQ(q);
  }
  listeners.add(openWanted);
  hub.addView(todoView);
  hub.addView(favView);
  // "Questions" is a switch of the module (hub.json → todo.questions, on unless set to false): the page asks before it adds
  // the ☰ item and the row. No answer (an old module, a module that is not up) keeps it off; a starting module is asked again
  (async function askQ(left) {
    try {
      const r = await fetch(`${API}/flags`, { headers: { "X-Hub": "1" } });
      if (r.ok) {
        Q.on = (await r.json().catch(() => ({}))).questions === true;
        if (Q.on) { hub.addView(qView); lastSub = ""; syncViews(); drawTiles(); }
        return;
      }
      if (r.status !== 503) return;
    } catch (e) { /* the module is not reachable yet */ }
    if (left > 0) setTimeout(() => askQ(left - 1), 5000);
  })(12);

  // "To do" and "Questions" as rows of the session list (Clean's detailed row: a 32 tile, the name, the time of the latest,
  // a preview line, a counter as the chats' badge). The nodes are made once and updated in place: a core redraw must not move them.
  // Where: under the list tabs, the page's own place sidebar.top (no node moved by hand).
  const SHORT = lang === "ru" ? { now: "сейчас", m: "м", h: "ч", d: "д" } : { now: "now", m: "m", h: "h", d: "d" };
  const short = (ts) => {
    const sec = Math.max(0, Date.now() / 1000 - ts);
    return sec < 60 ? SHORT.now : sec < 3600 ? Math.floor(sec / 60) + SHORT.m : sec < 86400 ? Math.floor(sec / 3600) + SHORT.h : Math.floor(sec / 86400) + SHORT.d;
  };
  const rowsBox = el("div", "td-rows");
  const mkRow = (id, label, file, opt) => {
    const b = el("button", "td-srow");
    b.type = "button";
    b.dataset.view = id;
    const tile = el("span", "td-srow-tile");
    tile.append(iconSpan(file));
    const nm = el("span", "td-srow-nm", label), at = el("span", "td-srow-at"), pv = el("span", "td-srow-pv");
    const n = el("span", "td-srow-n");   // the chats' badge in Clean: a red 16 r4 number, no chevron
    const nn = el("span", "td-srow-nn");
    n.append(nn);
    b.append(tile, nm, at, pv, n);
    b.addEventListener("click", () => hub.go(id));
    rowsBox.append(b);
    return { b, at, pv, n, nn, label, opt };
  };
  const R = { todo: mkRow("todo", T.todo, "checked-checkbox.svg", "row-todo"), questions: mkRow("questions", T.questions, "question-mark.svg", "row-questions"),
    fav: mkRow("favorites", T.fav, "star.svg", "row-favorites") };
  // each row can be hidden from the list in Settings → Look (the core keeps the choice in the browser and redraws the list);
  // the views stay in the ☰ menu whatever is chosen. A hidden row is still filled, so its badge is right when it comes back
  if (typeof hub.addOptions === "function") hub.addOptions({ title: T.opt_title, hint: T.opt_hint, options: [
    { key: "row-todo", label: T.opt_todo, on: true }, { key: "row-questions", label: T.opt_q, on: true }, { key: "row-favorites", label: T.opt_fav, on: true }] });
  const shown = (r) => (r === R.questions && !Q.on ? false : typeof hub.option === "function" ? hub.option(r.opt) : true);
  const put = (node, key, v) => { if (node[key] !== v) node[key] = v; };
  const attr = (node, k, v) => { if (v == null) { if (node.hasAttribute(k)) node.removeAttribute(k); } else if (node.getAttribute(k) !== v) node.setAttribute(k, v); };
  function fillRow(r, latest, preview, empty, n, current) {
    put(r.at, "textContent", latest ? short(latest) : "");
    put(r.pv, "textContent", preview || empty);
    r.pv.classList.toggle("td-none", !preview);
    put(r.nn, "textContent", n ? String(n > 99 ? "99+" : n) : "");
    r.n.hidden = !n;
    attr(r.b, "aria-current", String(current));
    attr(r.b, "aria-label", `${r.label}${n ? `: ${n}` : ""}. ${preview || empty}`);
  }
  function drawTiles() {
    const d = D.data, cur = location.hash.match(/^#\/x\/(todo|questions|favorites)/)?.[1];
    const now = d ? d.now.filter(visible) : [];
    const newest = now.reduce((a, x) => (!a || x.since > a.since ? x : a), null);
    fillRow(R.todo, newest?.since, newest ? titleOf(newest) : "", d ? T.row_todo_empty : T.loading, now.length, cur === "todo");
    const qs = d ? d.questions.filter((q) => !q.archived) : [];
    fillRow(R.questions, qs[0]?.ts, qs[0]?.title || "", d ? T.row_q_empty : T.loading, qs.filter((q) => q.unread).length, cur === "questions");
    { const f = favs()[0]; fillRow(R.fav, f?.ts, f?.title || "", d ? T.row_fav_empty : T.loading, 0, cur === "favorites"); }
    placeRows();
  }
  rowsBox.classList.add("place-tabs");
  let slotRoot = null;
  function placeRows() {
    let any = false;
    for (const r of Object.values(R)) { const on = shown(r); any ||= on; if (r.b.hidden === on) r.b.hidden = !on; }
    if (rowsBox.hidden === any) rowsBox.hidden = !any;   // all hidden: no box, so its top padding leaves no gap
    // the slot root may not be in the page yet when render runs (on the phone the list is built later): keep it anyway
    if (slotRoot && rowsBox.parentNode !== slotRoot) slotRoot.append(rowsBox);
  }
  hub.addSlot("sidebar.top", {   // under the list tabs "All / Now" (owner's choice, variant B)
    id: "todo-rows", order: 10,
    render(root, snap) { onSnap(snap); slotRoot = root; root.classList.add("td-rows-slot"); drawTiles(); },
  });
  window.addEventListener("hashchange", drawTiles);
  setInterval(drawTiles, 30000);   // "5m" ages without a snapshot
  load();
}
