# TV Guide for Samsung Tizen

A custom home screen for a Samsung The Frame 2022 (Tizen 6.5). It replaces hopping between
streaming apps with one remote-friendly guide: what each person is in the middle of, picks for
them, their YouTube, their watchlists, and every app on the TV, on one screen.

![Home: continue watching](docs/screenshots/home.jpg)

| Picks for each person | Second profile |
|---|---|
| ![Picks](docs/screenshots/picks.jpg) | ![Second profile](docs/screenshots/second-profile.jpg) |

*Screenshots use the made-up sample household (Asha and Ravi) that ships with the repo.*

## What it does

- **A tab per person, plus Together.** Each tab has rows for Continue watching, Picked for you,
  YouTube for you, YouTube channels, Watchlists, and All apps. Together shows shared-login apps
  and picks you'd both enjoy, with the newest Dropout and Nebula releases mixed in.
- **Live watchlists.** A PC script signs in to Netflix, Prime Video and JioHotstar once, then reads
  each person's Continue Watching and watchlist twice a day. The TV pulls them from the PC.
- **Recommendations** from TMDB, scored against what each person likes and filtered to what
  actually streams on the apps installed (region IN by default). Feedback from the TV
  (liked / didn't like / not interested) goes back into the scores.
- **Personal YouTube feeds** built from each person's Firefox profile (recommendations,
  subscriptions, history) with yt-dlp.
- **Unified search** across TMDB, with where each title streams, plus Stremio.
- **Hand-off hints.** Streaming apps don't allow profile deep links, so OK opens the app and tells you
  which profile to pick and where the title is ("it's under Continue Watching").

Built for the TV's Chromium 85 engine and a basic remote: arrow keys, OK, Back and Channel up/down.

## Layout

| Path | What it is |
|---|---|
| `apps/guide/` | The Guide (Tizen web app) |
| `apps/hello/`, `apps/launchtest/`, `apps/stats/` | Small test apps used while bringing the TV up |
| `scripts/devserver.py` | Browser preview of the apps on http://127.0.0.1:8765 |
| `scripts/collect_feedback.py` | Small PC server (port 8766) the TV talks to: feedback, YouTube feeds, watchlists |
| `scripts/watchlists.py` | Playwright scraper for Netflix / Prime Video / JioHotstar lists |
| `scripts/ytfeeds.py` | Per-person YouTube feeds from Firefox profiles |
| `scripts/recommend.py`, `scripts/artwork.py` | TMDB picks and artwork |
| `scripts/tvremote.py` | Sends remote keys / launches apps over the TV's local API |
| `docs/` | Build log (`HANDOFF.md`), TODO, debloat notes, wireframes |

## Your own data stays local

Everything personal lives in gitignored files. Each one has a committed `*.sample.*` twin that is
used when yours is missing, so a fresh clone runs on the sample household:

| Yours (gitignored) | Sample (committed) | Holds |
|---|---|---|
| `apps/guide/household.js` | `household.sample.js` | Profile names, PC address |
| `apps/guide/channels.js` | `channels.sample.js` | Shows in progress, YouTube channels, watchlists, apps |
| `apps/guide/recs.js`, `art.js` | `recs.sample.js`, `art.sample.js` | Generated picks and artwork |
| `scripts/household.json` | `household.sample.json` | People, their app profiles, Firefox profiles, TV/PC IPs |
| `scripts/taste.json` | `taste.sample.json` | Taste seeds for recommendations |

Also never committed: Samsung certificates, the TMDB key (`scripts/.tmdb-key`, `apps/guide/key.js`),
the TV pairing token, browser sign-ins (`scripts/.browser-profile/`) and viewing history
(`scripts/history/`).

## Getting started

1. **Preview in a browser:** `python scripts/devserver.py --sample`, then open
   http://127.0.0.1:8765/guide/. Arrow keys and Enter stand in for the remote.
2. **Make it yours:** copy each sample file above to its real name and fill in your household.
   Put a [TMDB API key](https://www.themoviedb.org/settings/api) in `scripts/.tmdb-key`, then run
   `python scripts/recommend.py` and `python scripts/artwork.py`.
3. **Watchlists (optional):** `pip install playwright && playwright install chromium`, then
   `python scripts/watchlists.py --login` once to sign in, and schedule `python scripts/watchlists.py`.
4. **Put it on the TV:** turn on Developer Mode on the TV with your PC's IP, install Tizen Studio
   with the Samsung certificate extension, create a certificate for your TV, then:
   ```
   sdb connect <tv-ip>:26101
   tizen package -t wgt -s <your-cert-profile> -o build -- apps/guide
   tizen install -n <file>.wgt -s <tv-ip>:26101 -- build
   ```
5. Run `python scripts/collect_feedback.py` on the PC (allow port 8766 from the TV in the firewall)
   so the TV can fetch watchlists and YouTube feeds and send feedback.

`docs/HANDOFF.md` is the full build log: TV quirks, what deep links work on Tizen 6.5, and what didn't.

## Limits

- Netflix, Prime Video and JioHotstar have no public APIs or profile deep links. Lists come from
  scraping your own signed-in sessions on your PC, and you pick the profile in the app.
- Tested on one TV (QA55LS03B, Tizen 6.5, Chromium 85) in India.
