"""Household settings shared by the scripts: who watches, their profile name in each app,
their Firefox profile (for YouTube), the TV and PC addresses, and TMDB title fixes.

Reads scripts/household.json (yours, gitignored). Without it, household.sample.json is used.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GUIDE = os.path.join(HERE, "..", "apps", "guide")


def mine_or_sample(folder, name, sample):
    """The real file if it exists, else the committed sample."""
    p = os.path.join(folder, name)
    return p if os.path.exists(p) else os.path.join(folder, sample)


H = json.load(open(mine_or_sample(HERE, "household.json", "household.sample.json"), encoding="utf-8"))
PEOPLE = H["people"]          # {person: {"firefox": profile suffix, "sites": {app: profile name}}}
TV = H.get("tv", "")
PC = H.get("pc", "")
TMDB_FIX = {k: tuple(v) for k, v in H.get("tmdb_fix", {}).items()}  # title -> (type, tmdb id)
CHANNELS_JS = mine_or_sample(GUIDE, "channels.js", "channels.sample.js")
TASTE = mine_or_sample(HERE, "taste.json", "taste.sample.json")
