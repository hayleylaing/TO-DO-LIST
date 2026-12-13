#!/usr/bin/env python3
"""Build week.json for the To do app from Google Calendar events.

sync mode: keep the non-calendar tasks already in week.json, refresh calendar tasks.
new mode:  start a new week from routine.json (+ optional extras), plus calendar tasks.

events.json: list of {"id","summary","start":{"dateTime"|"date"}} for the week.
extras.json (new mode): list of {"date","title","note","at"}.
"""
import argparse, json, re, datetime as dt, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DAYS = ["mon","tue","wed","thu","fri","sat","sun"]

def mins(hhmm):
    h, m = map(int, hhmm.split(":")); return h * 60 + m

def fmt_time(h, m):
    ap = "AM" if h < 12 else "PM"; h12 = h % 12 or 12
    return f"{h12}{':%02d' % m if m else ''}{ap}"

def norm(t):
    t = re.sub(r"^\d{1,2}(:\d\d)?(AM|PM)\s+", "", t.upper())
    return re.sub(r"[^A-Z0-9]", "", t)

def clean_title(summary, al):
    t = summary.strip().upper()
    t = al["titles"].get(t, t)
    for s in al["strip_suffixes"]:
        if t.endswith(s): t = t[: -len(s)].strip()
    return " ".join(al["names"].get(w, w) for w in t.split(" "))

def cal_tasks(events, start, others, al):
    end = (dt.date.fromisoformat(start) + dt.timedelta(days=6)).isoformat()
    have = {}
    for t in others: have.setdefault(t["date"], set()).add(norm(t["title"]))
    out, seen = [], set()
    for e in events:
        s = e.get("start", {})
        if "dateTime" not in s: continue  # all-day events are left to Hayley's own list
        when = dt.datetime.fromisoformat(s["dateTime"])
        d = when.date().isoformat()
        if not (start <= d <= end): continue
        title = clean_title(e.get("summary", ""), al)
        if not title or title in al.get("skip_titles", []) or norm(title) in have.get(d, set()): continue
        tid = "cal-" + re.sub(r"[^A-Za-z0-9_]", "", e["id"])
        if tid in seen: continue
        seen.add(tid)
        out.append({"id": tid, "title": f"{fmt_time(when.hour, when.minute)} {title}", "note": "",
                    "date": d, "order": when.hour * 60 + when.minute, "src": "cal"})
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True); ap.add_argument("--start", required=True)
    ap.add_argument("--mode", choices=["sync", "new"], default="sync")
    ap.add_argument("--extras"); ap.add_argument("--week", default=os.path.join(HERE, "..", "week.json"))
    a = ap.parse_args()
    al = json.load(open(os.path.join(HERE, "aliases.json")))
    events = json.load(open(a.events))
    if a.mode == "sync":
        cur = json.load(open(a.week))
        if cur.get("start") != a.start: sys.exit("week.json is for another week; use --mode new")
        others = [t for t in cur["tasks"] if t.get("src") != "cal"]
        retire = cur.get("retire", [])
    else:
        r = json.load(open(os.path.join(HERE, "routine.json")))
        wk = "w" + a.start.replace("-", "")
        others, retire = [], []
        for i, day in enumerate(DAYS):
            d = (dt.date.fromisoformat(a.start) + dt.timedelta(days=i)).isoformat()
            for n, (title, note, at) in enumerate(r[day], 1):
                others.append({"id": f"{wk}-{day}-r{n:02d}", "title": title, "note": note, "date": d, "order": mins(at)})
        for n, x in enumerate(json.load(open(a.extras)) if a.extras else [], 1):
            others.append({"id": f"{wk}-x{n:02d}", "title": x["title"].upper() if x["title"][:1].isalpha() else x["title"],
                           "note": x.get("note", ""), "date": x["date"], "order": mins(x.get("at", "23:00"))})
    tasks = others + cal_tasks(events, a.start, others, al)
    tasks.sort(key=lambda t: (t["date"], t["order"]))
    out = {"start": a.start, "tasks": tasks}
    if retire: out["retire"] = retire
    new = json.dumps(out, indent=1, ensure_ascii=False) + "\n"
    old = open(a.week).read() if os.path.exists(a.week) else ""
    if new == old: print("unchanged"); return
    open(a.week, "w").write(new); print(f"updated: {len(tasks)} tasks")

if __name__ == "__main__":
    main()
