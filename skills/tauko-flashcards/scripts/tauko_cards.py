#!/usr/bin/env python3
"""tauko_cards: build flashcard courses in tauko's format, quiz with spaced repetition, export to Anki.

No dependencies beyond the Python 3.8+ standard library.

Courses live in <home>/courses/<id>/ (course.json + decks/NN-<unit>.json), the same layout the
tauko app reads, so a course made here shows up in tauko's pane once tauko is installed.
Review progress lives in <home>/skill-progress/<id>.json and never touches the course files.
<home> is $TAUKO_HOME, else ~/.tauko.

Commands (all print JSON):
  build DRAFT.json [--id ID] [--force]   validate a drafted course and install it
  list                                    installed courses with due counts
  next COURSE [--n 8] [--new 5]           the next session: due reviews first, then new cards with their lessons
  grade COURSE CARD_ID ANSWER             check a typed answer and reschedule the card
  rate COURSE CARD_ID 1|2|3|4             reschedule by hand (self-graded cards, or overriding a verdict)
  stats COURSE                            new / learning / due now / due tomorrow
  export COURSE [--out FILE]              Anki-importable tab-separated file
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import unicodedata

DRILL_TYPES = ("qa", "cloze", "transform")
DEFAULT_LABELS = {
    "recognize": "What does it mean?",
    "produce": "Translate",
    "cloze": "Fill in",
    "transform": "Rewrite",
    "qa": "Answer",
    "lesson": "Learn",
}


# ---------- paths ----------

def home():
    return os.environ.get("TAUKO_HOME") or os.path.join(os.path.expanduser("~"), ".tauko")


def courses_dir():
    return os.path.join(home(), "courses")


def progress_path(course_id):
    return os.path.join(home(), "skill-progress", course_id + ".json")


def out(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=1))


def fail(msg, **extra):
    out({"ok": False, "error": msg, **extra})
    sys.exit(1)


# ---------- ids (same rules as tauko gen) ----------

_SLUG_MAP = str.maketrans({
    "á": "a", "à": "a", "â": "a", "ä": "a", "å": "a", "ã": "a", "ç": "c", "é": "e", "è": "e", "ê": "e",
    "ë": "e", "í": "i", "ì": "i", "î": "i", "ï": "i", "ñ": "n", "ó": "o", "ò": "o", "ô": "o", "ö": "o",
    "õ": "o", "ø": "o", "ú": "u", "ù": "u", "û": "u", "ü": "u",
})


def slug(s, default="course"):
    s = s.lower().translate(_SLUG_MAP).replace("ß", "ss")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if len(s) > 40:
        s = s[:40].rstrip("-")
    return s or default


# ---------- build ----------

def build(args):
    try:
        with open(args.draft, encoding="utf-8") as f:
            raw = f.read()
    except OSError as e:
        fail("can't read the draft: %s" % e)
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-z]*\n?|```$", "", raw).strip()
    try:
        gc = json.loads(raw)
    except json.JSONDecodeError as e:
        fail("the draft is not valid JSON: %s" % e)

    course = gc.get("course") or {}
    units = gc.get("units") or []
    if not course.get("title"):
        fail('course.title is missing')
    if not units:
        fail("the course has no units")

    cid = slug(args.id or course.get("title_en") or course["title"])
    dest = os.path.join(courses_dir(), cid)
    if os.path.exists(dest) and not args.force:
        fail("a course named %r already exists; pick another --id, or pass --force to replace it" % cid, id=cid)

    problems = []
    files = {}
    cf = {"id": cid, "title": course["title"]}
    for k in ("title_en", "subject", "description", "focus_label"):
        if course.get(k):
            cf[k] = course[k]
    if course.get("labels"):
        cf["labels"] = course["labels"]
    if course.get("chars"):
        cf["chars"] = course["chars"]
    files["course.json"] = cf

    n_lessons = n_cards = 0
    for i, u in enumerate(units, 1):
        uid = "%s-u%02d" % (cid, i)
        where = "unit %d (%s)" % (i, u.get("title", "untitled"))
        deck = {"id": uid, "title": u.get("title") or "Unit %d" % i}
        for k in ("subtitle", "level", "focus", "focus_note"):
            if u.get(k):
                deck[k] = u[k]
        src_lessons = u.get("lessons") or []

        def lesson_id(n):
            if isinstance(n, int) and 1 <= n <= len(src_lessons) and (src_lessons[n - 1].get("body") or "").strip():
                return "%s-l%02d" % (uid, n)
            return ""

        lessons, vocab, drills = [], [], []
        for j, ls in enumerate(src_lessons, 1):
            if not (ls.get("body") or "").strip():
                continue
            item = {"id": lesson_id(j), "title": ls.get("title") or "Lesson %d" % j, "body": ls["body"]}
            if ls.get("example"):
                item["example"] = ls["example"]
                item["example_translation"] = ls.get("example_translation", "")
            lessons.append(item)
        for j, v in enumerate(u.get("vocab") or [], 1):
            meanings = [m for m in (v.get("meanings") or []) if str(m).strip()]
            if not v.get("term") or not meanings:
                problems.append("%s, vocab %d: needs a term and at least one meaning" % (where, j))
                continue
            item = {"id": "%s-v%02d" % (uid, j), "term": v["term"], "meanings": meanings}
            if lesson_id(v.get("lesson")):
                item["lesson"] = lesson_id(v.get("lesson"))
            if v.get("example"):
                item["example"] = v["example"]
                item["example_translation"] = v.get("example_translation", "")
            vocab.append(item)
        for j, d in enumerate(u.get("drills") or [], 1):
            answers = [a for a in (d.get("answers") or []) if str(a).strip()]
            t = d.get("type")
            if t not in DRILL_TYPES:
                problems.append("%s, drill %d: type must be one of %s, got %r" % (where, j, "/".join(DRILL_TYPES), t))
                continue
            if not d.get("prompt") or not answers:
                problems.append("%s, drill %d: needs a prompt and at least one answer" % (where, j))
                continue
            if t == "cloze" and d["prompt"].count("___") != 1:
                problems.append('%s, drill %d: a cloze prompt needs exactly one "___"' % (where, j))
                continue
            item = {"id": "%s-q%02d" % (uid, j), "type": t, "prompt": d["prompt"], "answers": answers}
            if lesson_id(d.get("lesson")):
                item["lesson"] = lesson_id(d.get("lesson"))
            for k in ("hint", "translation", "note"):
                if d.get(k):
                    item[k] = d[k]
            if d.get("self_grade"):
                item["self_grade"] = True
            drills.append(item)
        if lessons:
            deck["lessons"] = lessons
        if vocab:
            deck["vocab"] = vocab
        if drills:
            deck["drills"] = drills
        if not vocab and not drills:
            problems.append("%s: has no cards" % where)
        n_lessons += len(lessons)
        n_cards += 2 * len(vocab) + len(drills)
        files["decks/%02d-%s.json" % (i, slug(u.get("title") or "unit", "unit"))] = deck

    if problems:
        fail("fix these in the draft and run build again", problems=problems)

    if os.path.exists(dest):
        for root, dirs, fs in os.walk(dest, topdown=False):
            for name in fs:
                os.remove(os.path.join(root, name))
            for name in dirs:
                os.rmdir(os.path.join(root, name))
    for name, obj in files.items():
        path = os.path.join(dest, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
    if args.force and os.path.exists(progress_path(cid)):
        os.remove(progress_path(cid))
    out({"ok": True, "id": cid, "path": dest, "title": course["title"], "units": len(units),
         "lessons": n_lessons, "cards": n_cards})


# ---------- load ----------

def load_course(cid):
    d = os.path.join(courses_dir(), cid)
    try:
        with open(os.path.join(d, "course.json"), encoding="utf-8") as f:
            course = json.load(f)
    except OSError:
        have = sorted(os.listdir(courses_dir())) if os.path.isdir(courses_dir()) else []
        fail("no course %r" % cid, installed=have)
    labels = dict(DEFAULT_LABELS)
    labels.update(course.get("labels") or {})
    deck_dir = os.path.join(d, "decks")
    cards, lessons = [], {}
    for name in sorted(os.listdir(deck_dir)) if os.path.isdir(deck_dir) else []:
        if not name.endswith(".json"):
            continue
        with open(os.path.join(deck_dir, name), encoding="utf-8") as f:
            deck = json.load(f)
        unit = deck.get("title", "")
        for ls in deck.get("lessons") or []:
            lessons[ls["id"]] = {"id": ls["id"], "kind": "lesson", "unit": unit, "title": ls.get("title", ""),
                                 "body": ls.get("body", ""), "example": ls.get("example", ""),
                                 "example_translation": ls.get("example_translation", "")}
        # Course order: each lesson's cards together, in lesson order, then cards with no lesson.
        # Within a lesson: term -> meaning cards, then drills, then meaning -> term cards, so a
        # word's two directions are never back to back (the first would give the second away).
        order = [ls["id"] for ls in deck.get("lessons") or []] + [""]
        for lid in order:
            recognize, produce = [], []
            for v in deck.get("vocab") or []:
                if v.get("lesson", "") != lid:
                    continue
                base = {"unit": unit, "lesson": lid, "example": v.get("example", ""),
                        "example_translation": v.get("example_translation", "")}
                recognize.append(dict(base, id=v["id"] + ":r", kind="recognize", prompt=v["term"],
                                      answers=v["meanings"], instruction=labels["recognize"]))
                produce.append(dict(base, id=v["id"] + ":p", kind="produce", prompt=" / ".join(v["meanings"]),
                                    answers=[v["term"]], instruction=labels["produce"]))
            drills = []
            for g in deck.get("drills") or []:
                if g.get("lesson", "") != lid:
                    continue
                drills.append({"id": g["id"], "kind": g["type"], "unit": unit, "lesson": lid,
                               "instruction": labels.get(g["type"], g["type"]), "prompt": g["prompt"],
                               "hint": g.get("hint", ""), "answers": g["answers"],
                               "translation": g.get("translation", ""), "note": g.get("note", ""),
                               "self_grade": bool(g.get("self_grade"))})
            cards += recognize + drills + produce
    return course, cards, lessons


def load_progress(cid):
    try:
        with open(progress_path(cid), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {"cards": {}, "lessons_seen": []}


def save_progress(cid, prog):
    path = progress_path(cid)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(prog, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def parse(ts):
    return dt.datetime.fromisoformat(ts)


# ---------- answer checking (port of tauko's internal/check) ----------

_ACCENTS = {
    "à": "a", "á": "a", "â": "a", "ã": "a", "ä": "a", "å": "a", "ā": "a", "ą": "a",
    "ç": "c", "ć": "c", "č": "c", "ď": "d", "đ": "d",
    "è": "e", "é": "e", "ê": "e", "ë": "e", "ē": "e", "ę": "e", "ě": "e",
    "ì": "i", "í": "i", "î": "i", "ï": "i", "ī": "i", "ł": "l", "ľ": "l",
    "ñ": "n", "ń": "n", "ň": "n",
    "ò": "o", "ó": "o", "ô": "o", "õ": "o", "ö": "o", "ø": "o", "ō": "o", "ő": "o",
    "ř": "r", "ś": "s", "š": "s", "ş": "s", "ß": "ss", "ť": "t",
    "ù": "u", "ú": "u", "û": "u", "ü": "u", "ū": "u", "ů": "u", "ű": "u",
    "ý": "y", "ÿ": "y", "ź": "z", "ż": "z", "ž": "z",
    "æ": "ae", "œ": "oe",
}


def fold(s):
    return "".join(_ACCENTS.get(ch, ch) for ch in s)


def normalize(s, english):
    s = unicodedata.normalize("NFC", s).strip().lower()
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-")):
        s = s.replace(a, b)
    s = s.rstrip(".!? \t\n")
    s = " ".join(s.replace(",", " ,").split()).replace(" ,", ",")
    # Spanish opening marks: "¿Qué hora es?" and "Qué hora es" are the same answer.
    s = s.lstrip("¿¡")
    if english:
        for p in ("to ", "a ", "an ", "the "):
            if s.startswith(p):
                s = s[len(p):]
    return s


def remove_parens(s):
    outp, depth = [], 0
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0:
            outp.append(ch)
    return "".join(outp)


def variants(answer, english):
    v = [normalize(answer, english)]
    if english and "(" in answer:
        v += [normalize(answer.replace("(", "").replace(")", ""), english), normalize(remove_parens(answer), english)]
    return v


def tolerance(s):
    n = len(s)
    return 2 if n >= 14 else 1 if n >= 5 else 0


def levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def check(given, accepted, english):
    g = normalize(given, english)
    best = {"verdict": "wrong", "expected": accepted[0] if accepted else ""}
    if not g:
        best["reason"] = "no answer"
        return best
    best_dist = None
    for a in accepted:
        for var in variants(a, english):
            if g == var:
                return {"verdict": "correct", "expected": a}
            if fold(g) == fold(var):
                best, best_dist = {"verdict": "close", "expected": a, "reason": "check the accents"}, 0
                continue
            d = levenshtein(g, var)
            if d <= tolerance(var) and (best_dist is None or d < best_dist):
                best, best_dist = {"verdict": "close", "expected": a, "reason": "typo"}, d
    return best


RATING = {"correct": 3, "close": 2, "wrong": 1}

# Leading articles in common Latin-script languages (es, fr, it, pt, de, nl, en).
ARTICLE = re.compile(r"^(el|la|los|las|un|una|le|les|l'|il|lo|gli|i|o|a|os|as|der|die|das|ein|eine|de|het|een|the|an?)\s*(?<=\s|')", re.I)


# ---------- scheduling (SM-2 style, ratings 1 again / 2 hard / 3 good / 4 easy) ----------

def schedule(state, rating, t):
    s = dict(state or {"reps": 0, "interval": 0.0, "ease": 2.5, "lapses": 0})
    if rating == 1:
        s["lapses"] += 1
        s["reps"] = 0
        s["interval"] = 0.0
        s["ease"] = max(1.3, s["ease"] - 0.2)
        due = t + dt.timedelta(minutes=1)  # back at the start of the next round
    else:
        if rating == 2:
            iv = 1.0 if s["reps"] == 0 else max(1.0, s["interval"] * 1.2)
            s["ease"] = max(1.3, s["ease"] - 0.15)
        else:
            iv = 1.0 if s["reps"] == 0 else 3.0 if s["reps"] == 1 else s["interval"] * s["ease"]
            if rating == 4:
                iv = max(iv * 1.3, 4.0 if s["reps"] == 0 else iv * 1.3)
                s["ease"] += 0.15
        s["reps"] += 1
        s["interval"] = round(iv, 2)
        due = t + dt.timedelta(days=s["interval"])
    s["due"] = due.isoformat()
    s["last"] = t.isoformat()
    s["last_rating"] = rating
    return s


def due_text(due, t):
    secs = (due - t).total_seconds()
    if secs < 3600:
        return "next round" if secs <= 120 else "in %d min" % round(secs / 60)
    if secs < 86400:
        return "in %d h" % round(secs / 3600)
    days = round(secs / 86400)
    return "tomorrow" if days == 1 else "in %d days" % days


# ---------- commands ----------

def public(card):
    """A card as shown to the learner: no answers, so they can't leak before grading."""
    keep = ("id", "kind", "unit", "instruction", "prompt", "hint", "self_grade")
    return {k: card[k] for k in keep if card.get(k)}


def cmd_next(args):
    course, cards, lessons = load_course(args.course)
    prog = load_progress(args.course)
    t = now()
    due, new = [], []
    for c in cards:
        st = prog["cards"].get(c["id"])
        if st is None:
            new.append(c)
        elif parse(st["due"]) <= t:
            due.append((parse(st["due"]), c))
    due.sort(key=lambda x: x[0])
    items = []
    for _, c in due[: args.n]:
        items.append(dict(public(c), review=True))
    seen = set(prog.get("lessons_seen", []))
    budget = min(args.new, args.n - len(items))
    for c in new[: max(0, budget)]:
        lid = c.get("lesson")
        if lid and lid not in seen and lid in lessons:
            items.append(lessons[lid])
            seen.add(lid)
        items.append(dict(public(c), review=False))
    prog["lessons_seen"] = sorted(seen)
    save_progress(args.course, prog)
    resp = {"ok": True, "course": course.get("title"), "items": items,
            "due_left": max(0, len(due) - args.n), "new_left": max(0, len(new) - max(0, budget))}
    if not items:
        upcoming = [parse(s["due"]) for s in prog["cards"].values()]
        resp["message"] = "nothing due" + (" — next card %s" % due_text(min(upcoming), t) if upcoming else "")
    out(resp)


def find_card(cards, cid):
    for c in cards:
        if c["id"] == cid:
            return c
    fail("no card %r in this course" % cid)


def cmd_grade(args):
    course, cards, _ = load_course(args.course)
    c = find_card(cards, args.card)
    extras = {k: c[k] for k in ("note", "translation", "example", "example_translation") if c.get(k)}
    if c.get("self_grade"):
        out({"ok": True, "verdict": "self", "model_answer": c["answers"][0], **extras,
             "next_step": "show the model answer, ask the learner to rate 1-4, then run rate"})
        return
    res = check(args.answer, c["answers"], english=c["kind"] == "recognize")
    if res["verdict"] == "wrong" and c["kind"] == "produce":
        # "café con leche" for "el café con leche": right word, missing article.
        bare = [ARTICLE.sub("", a, count=1) for a in c["answers"]]
        if any(b != a for a, b in zip(c["answers"], bare)) and check(args.answer, bare, False)["verdict"] != "wrong":
            res = {"verdict": "close", "expected": c["answers"][0], "reason": "include the article"}
    prog = load_progress(args.course)
    t = now()
    prog["cards"][c["id"]] = schedule(prog["cards"].get(c["id"]), RATING[res["verdict"]], t)
    save_progress(args.course, prog)
    others = [a for a in c["answers"] if a != res["expected"]][:3]
    out({"ok": True, **res, "also_accepted": others, **extras,
         "next_due": due_text(parse(prog["cards"][c["id"]]["due"]), t)})


def cmd_rate(args):
    _, cards, _ = load_course(args.course)
    c = find_card(cards, args.card)
    prog = load_progress(args.course)
    t = now()
    prog["cards"][c["id"]] = schedule(prog["cards"].get(c["id"]), args.rating, t)
    save_progress(args.course, prog)
    out({"ok": True, "card": c["id"], "rating": args.rating,
         "next_due": due_text(parse(prog["cards"][c["id"]]["due"]), t)})


def stats_for(cid):
    course, cards, _ = load_course(cid)
    prog = load_progress(cid)
    t = now()
    tomorrow = t + dt.timedelta(days=1)
    s = {"id": cid, "title": course.get("title"), "cards": len(cards), "new": 0, "learning": 0,
         "known": 0, "due_now": 0, "due_by_tomorrow": 0}
    for c in cards:
        st = prog["cards"].get(c["id"])
        if st is None:
            s["new"] += 1
            continue
        if st["reps"] >= 2 and st["interval"] >= 7:
            s["known"] += 1
        else:
            s["learning"] += 1
        due = parse(st["due"])
        if due <= t:
            s["due_now"] += 1
        if due <= tomorrow:
            s["due_by_tomorrow"] += 1
    return s


def cmd_stats(args):
    out(dict(ok=True, **stats_for(args.course)))


def cmd_list(_args):
    d = courses_dir()
    ids = sorted(x for x in os.listdir(d) if os.path.isfile(os.path.join(d, x, "course.json"))) if os.path.isdir(d) else []
    out({"ok": True, "home": home(), "courses": [stats_for(i) for i in ids]})


def cmd_export(args):
    course, cards, _ = load_course(args.course)
    path = args.out or os.path.join(os.getcwd(), args.course + "-anki.txt")

    def clean(s):
        return (s or "").replace("\t", " ").replace("\n", "<br>")

    rows = 0
    with open(path, "w", encoding="utf-8") as f:
        f.write("#separator:tab\n#html:true\n#columns:Front\tBack\tTags\n")
        for c in cards:
            front = "<small>%s</small><br>%s" % (clean(c["instruction"]), clean(c["prompt"]))
            if c.get("hint"):
                front += "<br><i>%s</i>" % clean(c["hint"])
            back = "<b>%s</b>" % clean(c["answers"][0])
            if len(c["answers"]) > 1:
                back += "<br><small>also: %s</small>" % clean(", ".join(c["answers"][1:4]))
            for k in ("translation", "note", "example"):
                if c.get(k):
                    back += "<br>%s" % clean(c[k])
            tags = "%s %s" % (args.course, slug(c["unit"], "unit"))
            f.write("%s\t%s\t%s\n" % (front, back, tags))
            rows += 1
    out({"ok": True, "path": path, "cards": rows, "course": course.get("title")})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("draft")
    b.add_argument("--id")
    b.add_argument("--force", action="store_true")
    b.set_defaults(fn=build)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    n = sub.add_parser("next")
    n.add_argument("course")
    n.add_argument("--n", type=int, default=8)
    n.add_argument("--new", type=int, default=5)
    n.set_defaults(fn=cmd_next)
    g = sub.add_parser("grade")
    g.add_argument("course")
    g.add_argument("card")
    g.add_argument("answer")
    g.set_defaults(fn=cmd_grade)
    r = sub.add_parser("rate")
    r.add_argument("course")
    r.add_argument("card")
    r.add_argument("rating", type=int, choices=(1, 2, 3, 4))
    r.set_defaults(fn=cmd_rate)
    s = sub.add_parser("stats")
    s.add_argument("course")
    s.set_defaults(fn=cmd_stats)
    e = sub.add_parser("export")
    e.add_argument("course")
    e.add_argument("--out")
    e.set_defaults(fn=cmd_export)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
