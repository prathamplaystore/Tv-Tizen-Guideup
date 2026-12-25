"""Refresh each person's watchlists and "continue watching" from the apps' websites.

Uses its own browser profile (scripts/.browser-profile, gitignored) that you sign in to once:
  python scripts/watchlists.py --login     opens a browser window; sign in to Netflix,
                                           Prime Video and JioHotstar, then close it
  python scripts/watchlists.py             reads every profile's lists in the background and
                                           writes scripts/history/lists.json (gitignored), which
                                           scripts/collect_feedback.py serves to the TV at /lists
Titles go straight from the page into that file, with TMDB backdrop paths for the TV's tiles. If a site has signed out, its entry is
marked "signin" so the Guide can say so, and the last good lists are kept.
"""
import json
import os
import re
import sys
import time

from playwright.sync_api import sync_playwright

import household

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(HERE, ".browser-profile")
OUT = os.path.join(HERE, "history", "lists.json")
# person -> profile name in each app (scripts/household.json)
PEOPLE = {p: v["sites"] for p, v in household.PEOPLE.items()}
MAX = 30

# Titles in a scope: Netflix cards are links (?jbv= or /title/) with the title in aria-label,
# Prime cards carry data-card-title or are /detail/ links, JioHotstar cards are /in/shows/ or /in/movies/
# links; those take the title from aria-label or the image alt.
CARDS = """(root) => {
  const seen = new Set(), out = [];
  const add = t => { t = (t || '').trim(); if (t && t.length < 120 && !seen.has(t)) { seen.add(t); out.push(t); } };
  root.querySelectorAll('[data-card-title], a[href*="jbv="], a[href*="/title/"], a[href*="/detail/"], a[href*="/in/shows/"], a[href*="/in/movies/"]').forEach(e => {
    if (e.closest('[data-uia*="notification"], nav, header')) return;
    const img = e.querySelector('img[alt]');
    add(e.getAttribute('data-card-title') || e.getAttribute('aria-label') || (img && img.getAttribute('alt')));
  });
  return out;
}"""
COLLECT = "() => (" + CARDS + ")(document.querySelector('main') || document.body)"
# The row under a heading (e.g. "Continue watching", "My List"): climb from the heading while the block
# still holds only that one row heading, then read its cards (or, failing that, its poster image alts).
ROW = """(pat) => {
  const cards = """ + CARDS + """, re = new RegExp(pat, 'i');
  const match = e => !e.closest('nav, header, aside') && re.test(e.textContent.trim());
  const h = [...document.querySelectorAll('h1, h2, h3, h4')].find(match)
         || [...document.querySelectorAll('span, div')].find(e => e.children.length <= 2 && match(e));
  if (!h) return [];
  const heads = n => n.querySelectorAll('h1, h2, h3, h4').length;
  let n = h;
  while (n.parentElement && n.parentElement !== document.body && heads(n.parentElement) <= 1) n = n.parentElement;
  let t = cards(n);
  if (!t.length) t = [...new Set([...n.querySelectorAll('img[alt]')].map(i => i.getAttribute('alt').trim()).filter(a => a && a.length < 120))];
  return t;
}"""
CONTINUE = "^continue watching"


def clean(t):
    """'24 (India), Show, Season 1, Episode 16, 39 minutes left' -> '24 (India)'; 'X - Season 2' -> 'X'."""
    t = re.split(r",\s*(?:Show|Movie|Film|Season|Episode|Sports|Live)\b", t)[0]
    t = t.split(", Where ")[0]
    t = re.sub(r"\s*[-:–]\s*Season\s+\d+$", "", t)
    return t.strip()


def tidy(r):
    return {k: list(dict.fromkeys(clean(t) for t in v if clean(t)))[:MAX] for k, v in r.items()}


def scroll(page, n=6):
    for _ in range(n):
        page.mouse.wheel(0, 2500)
        page.wait_for_timeout(700)


def signed_out(page):
    return "/login" in page.url or "signin" in page.url or "ap/signin" in page.url


def netflix(page, who):
    page.goto("https://www.netflix.com/ProfilesGate", wait_until="domcontentloaded")  # always shows the picker
    page.wait_for_timeout(2500)
    if signed_out(page):
        return None
    page.locator("[data-uia^='profile-selector+tile']").filter(has_text=who).first.click(timeout=8000)
    page.wait_for_timeout(3500)
    scroll(page, 6)
    # Netflix's current layout shows My List as a row on /browse (its /browse/my-list page shows the same rows)
    return {"watchlist": page.evaluate(ROW, "^my list$")[:MAX], "continue": page.evaluate(ROW, CONTINUE)[:MAX]}


def prime(page, who):
    page.goto("https://www.primevideo.com/storefront", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    if signed_out(page) or page.locator("a[href*='signin']").filter(has_text="Sign in").count():
        return None
    page.locator("[aria-label='Profile, Settings, and Account']").first.click(timeout=8000)
    page.wait_for_timeout(800)
    # The menu lists every profile except the active one, so a missing name means it is already active.
    found = page.evaluate("""(who) => { const bs = [...document.querySelectorAll("[aria-label='Profiles'] button")];
        const b = bs.find(e => e.textContent.trim() === who); if (b) b.click(); return b ? 'switched' : bs.length; }""", who)
    if not found:
        raise RuntimeError("Prime profile menu did not open")
    page.wait_for_timeout(3500)
    page.goto("https://www.primevideo.com/storefront", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    scroll(page, 3)
    cont = page.evaluate(ROW, CONTINUE)
    page.goto("https://www.primevideo.com/mystuff/watchlist", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    scroll(page)
    return {"watchlist": page.evaluate(COLLECT)[:MAX], "continue": cont[:MAX]}


def hotstar(page, who):
    page.goto("https://www.hotstar.com/in/onboarding/profile", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    if "/onboarding/profile" not in page.url:
        return None  # signed out: it sends you to the login page instead of the picker
    page.locator("div", has_text=who).last.click(timeout=8000)
    page.wait_for_timeout(5000)
    scroll(page, 4)
    return {"watchlist": page.evaluate(ROW, "^watchlist$")[:MAX], "continue": page.evaluate(ROW, CONTINUE)[:MAX]}


SITES = {"Netflix": netflix, "Prime Video": prime, "JioHotstar": hotstar}


def browser(p, headless):
    return p.chromium.launch_persistent_context(PROFILE, headless=headless, viewport={"width": 1400, "height": 900},
                                                args=["--disable-blink-features=AutomationControlled"])


def login():
    with sync_playwright() as p:
        ctx = browser(p, headless=False)
        for url in ("https://www.netflix.com/login", "https://www.primevideo.com/", "https://www.hotstar.com/in"):
            ctx.new_page().goto(url)
        if ctx.pages and ctx.pages[0].url == "about:blank":
            ctx.pages[0].close()
        print("Sign in, then close the browser window.")
        while ctx.pages:
            time.sleep(1)
        ctx.close()


def artwork(people, known):
    """TMDB backdrop path for every title, so the TV can show art (title -> path, "" if none)."""
    try:
        import artwork as aw
        from recommend import cache, CACHE
    except Exception as e:  # no TMDB key on this PC: titles still work, just without art
        print("  art skipped (%s)" % e)
        return known
    out = {}
    for sites in people.values():
        for lists in sites.values():
            for t in lists["watchlist"] + lists["continue"]:
                if t in out:
                    continue
                if t in known:
                    out[t] = known[t]; continue
                try:
                    r, _ = aw.art(t)
                except Exception:
                    continue
                out[t] = (r or {}).get("backdrop_path") or ""
    json.dump(cache, open(CACHE, "w", encoding="utf-8"))
    print("  art: %d of %d titles" % (sum(1 for v in out.values() if v), len(out)))
    return out


def refresh():
    old = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    out = {"at": int(time.time()), "people": old.get("people", {}), "status": {}}
    with sync_playwright() as p:
        ctx = browser(p, headless=True)
        page = ctx.new_page()
        for person, names in PEOPLE.items():
            got = out["people"].setdefault(person, {})
            for site, name in names.items():
                try:
                    r = SITES[site](page, name)
                except Exception as e:
                    print("  %s / %s: failed (%s)" % (person, site, str(e).splitlines()[0][:100]))
                    out["status"][site] = out["status"].get(site) or "error"
                    continue
                if r is None:
                    print("  %s: signed out; run with --login" % site)
                    out["status"][site] = "signin"
                    continue
                got[site] = r = tidy(r)
                out["status"].setdefault(site, "ok")
                print("  %s / %s: %d on the list, %d in progress" % (person, site, len(r["watchlist"]), len(r["continue"])))
        ctx.close()
    out["art"] = artwork(out["people"], old.get("art", {}))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    login() if "--login" in sys.argv else refresh()
