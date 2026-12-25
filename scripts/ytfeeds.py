"""Build each person's YouTube row for the Guide from their own signed-in YouTube.

For each person below, reads YouTube with that person's Firefox sign-in (yt-dlp):
  :ytrec   home-page recommendations
  :ytsubs  subscriptions feed (newest uploads from channels they follow)
  :ythis   watch history (only used to hide what they have already seen)
and writes scripts/history/ytfeed.json (gitignored), which scripts/collect_feedback.py
serves to the TV at http://<pc>:8766/ytfeed. Subscription uploads from the person's top
channels (their YouTube channels in apps/guide/channels.js) come first, then the mix
alternates recommendations and other subscriptions. Shorts and watched videos are dropped.

Cookies are read straight from Firefox on this PC and never written anywhere.
Usage: python scripts/ytfeeds.py        (the scheduled task runs it every 30 minutes)
"""
import json
import os
import re
import sys
import time

import yt_dlp

import household

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "history", "ytfeed.json")
CHANNELS_JS = household.CHANNELS_JS
FF = os.path.join(os.environ.get("APPDATA", ""), "Mozilla", "Firefox", "Profiles")
PEOPLE = {p: v["firefox"] for p, v in household.PEOPLE.items()}  # person -> Firefox profile name suffix
FEED_MAX, REC_N, SUB_N, HIST_N = 30, 40, 60, 300


def profile_dir(suffix):
    for d in os.listdir(FF) if os.path.isdir(FF) else []:
        if d.endswith("." + suffix):
            return os.path.join(FF, d)
    return None


def top_cids(person):
    """Channel ids of the person's YouTube channels in channels.js."""
    src = open(CHANNELS_JS, encoding="utf-8").read()
    out = []
    for line in src.splitlines():
        if "'" + person + "'" in line or '"' + person + '"' in line:
            out += re.findall(r"UC[\w-]{22}", line)
    return out


def feed(ydl, url, n):
    ydl.params["playlistend"] = n
    try:
        info = ydl.extract_info(url, download=False)
    except Exception as e:
        print("  %s failed: %s" % (url, str(e).splitlines()[0][:120]))
        return None
    out = []
    for e in info.get("entries") or []:
        out.append(e)
        if len(out) >= n:
            break
    return out


def item(e, src):
    return {"v": e.get("id"), "t": e.get("title") or "", "ch": e.get("channel") or e.get("uploader") or "",
            "cid": e.get("channel_id") or "", "d": e.get("duration") or 0, "s": src}


def build(person, prof):
    opts = {"quiet": True, "no_warnings": True, "extract_flat": "in_playlist", "skip_download": True,
            "cookiesfrombrowser": ("firefox", prof, None, None)}
    with yt_dlp.YoutubeDL(opts) as ydl:
        hist = feed(ydl, ":ythis", HIST_N)
        if hist is None:
            return None  # not signed in
        seen = {e.get("id") for e in hist}
        recs = feed(ydl, ":ytrec", REC_N) or []
        subs = feed(ydl, ":ytsubs", SUB_N) or []

    def ok(e):
        d = e.get("duration")
        return e.get("id") and e.get("id") not in seen and not (d and d <= 75) and "/shorts/" not in (e.get("url") or "")

    top = set(top_cids(person))
    recs = [item(e, "rec") for e in recs if ok(e)]
    subs = [item(e, "sub") for e in subs if ok(e)]
    first = [s for s in subs if s["cid"] in top][:6]
    rest = [s for s in subs if s not in first]
    mix, taken = list(first), {s["v"] for s in first}
    for i in range(max(len(recs), len(rest))):
        for lst in (recs, rest):
            if i < len(lst) and lst[i]["v"] not in taken and len(mix) < FEED_MAX:
                mix.append(lst[i]); taken.add(lst[i]["v"])
    print("  %s: %d recommended, %d subscriptions, %d hidden as watched -> %d in row"
          % (person, len(recs), len(subs), len(seen), len(mix)))
    return mix


def main():
    old = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    out = dict(old)
    for person, suffix in PEOPLE.items():
        prof = profile_dir(suffix)
        if not prof:
            print("  %s: no Firefox profile *.%s" % (person, suffix)); continue
        mix = build(person, prof)
        if mix:
            out[person] = {"at": int(time.time()), "v": mix}
        else:
            print("  %s: not signed in to YouTube in Firefox (%s); keeping the last list" % (person, suffix))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
