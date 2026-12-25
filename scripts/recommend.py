"""Build the Guide's recommendation channels from taste seeds, using TMDB.

For each person in scripts/taste.json: look up every seed on TMDB, collect TMDB's
"recommendations" for it, score candidates by how many (weighted) seeds point at them,
keep only titles streaming in India on an app we have installed, and write
apps/guide/recs.js (window.RECS) with per-person picks plus a "together" list.

Runs on the laptop only. The key is read from scripts/.tmdb-key and never ends up in
the app. Viewing data stays local; TMDB only sees title lookups.
Optional inputs in scripts/history/ (gitignored, never committed); the file name must
contain the person's name, e.g. netflix-pragya.csv:
  netflix-<name>.csv        Netflix "Download all" viewing activity (Title,Date)
  prime-<name>.txt          Prime Video watch history, one title per line
  watch-history-<name>.json YouTube Takeout history (only reported, not used for TMDB picks)
  feedback.json             Guide feedback collected by scripts/collect_feedback.py
Usage: python scripts/recommend.py
"""
import csv
import glob
import re
import json
import os
from collections import Counter
import time
import urllib.parse
import urllib.request

import household

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.join(HERE, ".tmdb-key")).read().strip()
OUT = os.path.join(HERE, "..", "apps", "guide", "recs.js")
CACHE = os.path.join(HERE, ".tmdb-cache.json")
REGION = "IN"
PER_PERSON, TOGETHER = 20, 20

# TMDB provider name -> (service label, Tizen app id) for apps installed on the TV.
APPS = {
    "Netflix": ("Netflix", "org.tizen.netflix-app"),
    "Netflix basic with Ads": ("Netflix", "org.tizen.netflix-app"),
    "Amazon Prime Video": ("Prime Video", "org.tizen.primevideo"),
    "Amazon Prime Video with Ads": ("Prime Video", "org.tizen.primevideo"),
    "JioHotstar": ("JioHotstar", "fiZNCxMH9Y.Hotstar"),
    "Hotstar": ("JioHotstar", "fiZNCxMH9Y.Hotstar"),
    "Disney Plus Hotstar": ("JioHotstar", "fiZNCxMH9Y.Hotstar"),
    "Jio Cinema": ("JioHotstar", "fiZNCxMH9Y.Hotstar"),
    "Zee5": ("ZEE5", "wKDM33Rods.ZEE5"),
    "Sony Liv": ("SonyLIV", "EUKHUxrGQA.SonyLIV"),
    "Apple TV": ("Apple TV", "com.samsung.tv.aria-video"),
    "Apple TV Plus": ("Apple TV", "com.samsung.tv.aria-video"),
    "Apple TV+": ("Apple TV", "com.samsung.tv.aria-video"),
    "Crunchyroll": ("Crunchyroll", "OGLLvqej7u.CrunchyrollWebApp"),
}

# Apps with one shared login (no profiles). "Watch together" only picks from these; Dropout and
# Nebula are not in TMDB, so the Guide fills in their latest releases itself.
SHARED = {"Apple TV", "Crunchyroll", "ZEE5", "SonyLIV"}

cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
unmapped = set()


def tmdb(path, **params):
    params["api_key"] = KEY
    url = "https://api.themoviedb.org/3" + path + "?" + urllib.parse.urlencode(params)
    ck = path + "?" + urllib.parse.urlencode(sorted((k, v) for k, v in params.items() if k != "api_key"))
    if ck in cache:
        return cache[ck]
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                data = json.load(r)
            cache[ck] = data
            return data
        except Exception:
            time.sleep(1 + attempt)
    return {}


def find(seed):
    """TMDB hit for a seed; sets seed["type"] when it was "any"."""
    if seed.get("id"):
        return {"id": seed["id"]}
    if seed["type"] == "any":
        for r in tmdb("/search/multi", query=seed["t"]).get("results") or []:
            if r.get("media_type") in ("tv", "movie"):
                seed["type"] = r["media_type"]
                return r
        return None
    res = tmdb("/search/" + seed["type"], query=seed["t"]).get("results") or []
    return res[0] if res else None


def norm(t):
    return re.sub(r"[^a-z0-9]+", "", (t or "").lower())


SHOW_PART = re.compile(r":\s*(Season|Series|Part|Volume|Chapter|Limited Series|Episode|Book)\b", re.I)


def load_history(name):
    """Seeds and watched titles for one person from scripts/history/."""
    hist = os.path.join(HERE, "history")
    low, seeds, watched = name.lower(), [], set()
    for path in glob.glob(os.path.join(hist, "netflix*.csv")):
        if low not in os.path.basename(path).lower():
            continue
        counts, last = Counter(), {}
        with open(path, encoding="utf-8-sig") as f:
            for i, row in enumerate(csv.DictReader(f)):
                title = (row.get("Title") or "").strip()
                m = SHOW_PART.search(title)
                show = title[:m.start()].strip() if m else title
                counts[show] += 1
                last.setdefault(show, i)  # Netflix lists newest first
        ranked = sorted(counts, key=lambda t: (-min(counts[t], 10), last[t]))
        for t in ranked[:40]:
            seeds.append({"t": t, "type": "tv" if counts[t] > 1 else "any", "w": 1.0 if counts[t] >= 3 else 0.5, "src": "netflix"})
        watched |= {norm(t) for t in counts}
        print("  netflix history: %d titles from %s" % (len(counts), os.path.basename(path)))
    for path in glob.glob(os.path.join(hist, "prime*.txt")):
        if low not in os.path.basename(path).lower():
            continue
        titles = [l.strip() for l in open(path, encoding="utf-8") if l.strip()]
        seeds += [{"t": t, "type": "any", "w": 0.8, "src": "prime"} for t in titles[:30]]
        watched |= {norm(t) for t in titles}
        print("  prime history: %d titles" % len(titles))
    for path in glob.glob(os.path.join(hist, "watch-history*.json")):
        if low not in os.path.basename(path).lower():
            continue
        ch = Counter((e.get("subtitles") or [{}])[0].get("name") for e in json.load(open(path, encoding="utf-8")))
        ch.pop(None, None)
        print("  youtube top channels:", ", ".join("%s (%d)" % kv for kv in ch.most_common(10)))
    return seeds, watched


def load_feedback():
    path = os.path.join(HERE, "history", "feedback.json")
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}


def where(kind, tid, only=None):
    """First installed app streaming this title in India (subscription), else None."""
    provs = tmdb("/%s/%d/watch/providers" % (kind, tid)).get("results", {}).get(REGION, {})
    for p in provs.get("flatrate", []):
        if p["provider_name"] in APPS:
            if only is None or APPS[p["provider_name"]][0] in only:
                return APPS[p["provider_name"]]
        else:
            unmapped.add(p["provider_name"])
    return None


def picks_for(seeds, dislikes=()):
    seen, scores = set(), {}
    for kind, tid in dislikes:  # titles marked "didn't like" pull their neighbours down
        for r in tmdb("/%s/%d/recommendations" % (kind, tid)).get("results", []):
            k = (r.get("media_type") or kind, r["id"])
            e = scores.setdefault(k, {"r": r, "kind": k[0], "score": 0.0, "because": []})
            e["score"] -= 0.7
        seen.add((kind, tid))
    for s in seeds:
        hit = find(s)
        if not hit:
            print("  not found:", s["t"])
            continue
        seen.add((s["type"], hit["id"]))
        for page in (1, 2):
            for r in tmdb("/%s/%d/recommendations" % (s["type"], hit["id"]), page=page).get("results", []):
                kind = r.get("media_type") or s["type"]
                if kind not in ("tv", "movie"):
                    continue
                k = (kind, r["id"])
                e = scores.setdefault(k, {"r": r, "kind": kind, "score": 0.0, "because": []})
                e["score"] += s["w"] / page
                if s["t"] not in e["because"]:
                    e["because"].append(s["t"])
    for k in seen:
        scores.pop(k, None)
    for e in scores.values():  # small nudge for well-rated, recent titles
        r = e["r"]
        e["score"] += (r.get("vote_average") or 0) / 20.0
        year = (r.get("first_air_date") or r.get("release_date") or "0")[:4]
        e["year"] = year
        if year.isdigit() and int(year) >= 2024:
            e["score"] += 0.3
    return scores


def item(e, app):
    r = e["r"]
    return {
        "title": r.get("name") or r.get("title"), "kind": e["kind"], "year": e["year"],
        "service": app[0], "app": app[1], "tmdb": r["id"],
        "poster": r.get("poster_path"), "backdrop": r.get("backdrop_path"),
        "rating": round(r.get("vote_average") or 0, 1),
        "why": "Because you watched " + " and ".join(e["because"][:2]),
        "overview": (r.get("overview") or "")[:220],
    }


def top(scores, n, exclude=(), watched=(), only=None):
    out = []
    for k, e in sorted(scores.items(), key=lambda kv: -kv[1]["score"]):
        if k in exclude or not e["because"] or norm(e["r"].get("name") or e["r"].get("title")) in watched:
            continue
        app = where(e["kind"], k[1], only)
        if app:
            out.append((k, item(e, app)))
        if len(out) >= n:
            break
    return out


def main():
    people = json.load(open(household.TASTE, encoding="utf-8"))["people"]
    feedback = load_feedback()
    scores, recs, hidden, watched_by = {}, {}, {}, {}
    for name, seeds in people.items():
        print("scoring", name)
        hist_seeds, watched = load_history(name)
        have = {norm(s["t"]) for s in seeds}
        seeds = seeds + [s for s in hist_seeds if norm(s["t"]) not in have]
        likes, dislikes, skip = [], [], set()
        for key, f in feedback.items():
            if f.get("who") not in (name, "both"):
                continue
            kind, tid = key.split(":")[0], int(key.split(":")[1])
            skip.add((kind, tid))
            if f.get("v") == "liked":
                likes.append({"t": f.get("title") or key, "type": kind, "id": tid, "w": 1.0})
            elif f.get("v") == "disliked":
                dislikes.append((kind, tid))
        if feedback:
            print("  feedback: %d liked, %d disliked, %d hidden" % (len(likes), len(dislikes), len(skip) - len(likes) - len(dislikes)))
        scores[name] = picks_for(seeds + likes, dislikes)
        hidden[name], watched_by[name] = skip, watched
        recs[name] = [it for _, it in top(scores[name], PER_PERSON, skip, watched)]
    # Together, on shared apps only: titles both lists point at first (ranked by the weaker
    # score), then each person's strongest single-person matches.
    a, b = list(people)[:2]
    both = {k: dict(scores[a][k], score=min(scores[a][k]["score"], scores[b][k]["score"]),
                    because=scores[a][k]["because"][:1] + [t for t in scores[b][k]["because"] if t not in scores[a][k]["because"][:1]][:1])
            for k in set(scores[a]) & set(scores[b])}
    skip, seen = hidden[a] | hidden[b], watched_by[a] | watched_by[b]
    together = [it for _, it in top(both, TOGETHER, skip, seen, SHARED)]
    for it in together:
        it["why"] = it["why"].replace("Because you watched", "You'd both like it:", 1)
    # Then single-person matches, alternating between the two of you.
    taken = {it["tmdb"] for it in together}
    solo = [[(k, it) for k, it in top({k: e for k, e in scores[name].items() if k not in both},
                                      TOGETHER, skip, seen, SHARED)] for name in (a, b)]
    for i in range(TOGETHER):
        for name, lst in zip((a, b), solo):
            if i < len(lst) and lst[i][1]["tmdb"] not in taken and len(together) < TOGETHER:
                it = lst[i][1]
                it["why"] = it["why"].replace("Because you watched", "For %s, who liked" % name, 1)
                together.append(it)
                taken.add(it["tmdb"])
    recs["together"] = together
    json.dump(cache, open(CACHE, "w", encoding="utf-8"))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("// Generated by scripts/recommend.py on %s. Do not edit by hand.\n" % time.strftime("%Y-%m-%d"))
        f.write("window.RECS = " + json.dumps(recs, ensure_ascii=False, indent=1) + ";\n")
    for name, items in recs.items():
        print("\n%s:" % name)
        for it in items:
            print("  %-40s %-5s %-12s %s" % (it["title"][:40], it["year"], it["service"], it["why"][:60]))
    if unmapped:
        print("\nproviders seen but not installed:", ", ".join(sorted(unmapped)))


if __name__ == "__main__":
    main()
