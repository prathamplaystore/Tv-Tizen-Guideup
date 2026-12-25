# TODO

Open work for the TV Guide. Newest decisions are in `HANDOFF.md`; this is the running list.
Tick items off (`[x]`) as they land, with the commit.

## Needs you at the PC
- [ ] **Firewall rule** (admin PowerShell) so the TV can reach the PC on port 8766. Unblocks feedback sync and the YouTube feeds below.
      `New-NetFirewallRule -DisplayName "TV Guide feedback (port 8766, TV only)" -Direction Inbound -Protocol TCP -LocalPort 8766 -RemoteAddress 192.168.68.62 -Profile Private -Action Allow`
- [x] **Signed in to YouTube** in Firefox on the PC (both profiles), 2026-12-06.
- [x] **Viewing history exports** (2026-12-06): Netflix CSV for both profiles, Prime Video history for both. YouTube Takeout not done (yt-dlp history feed may replace it).

## YouTube: personal recommendations and subscriptions
- [x] yt-dlp + Firefox (one Firefox profile per person, set in `scripts/household.json`); `:ytrec`, `:ytsubs`, `:ythis` work for both.
- [x] `scripts/ytfeeds.py`: per person, top-channel uploads first, then recommendations and subscriptions alternating; Shorts and watched videos dropped.
- [x] Served by `scripts/collect_feedback.py` at `/ytfeed?who=` (Startup-folder shortcut, python.exe so the existing Python firewall rule covers it).
- [x] Scheduled task "TV Guide YouTube feeds" every 30 minutes.
- [x] Guide: "YouTube for you" row per person; videos started from the Guide are hidden.
- [ ] Top channel list per person (from the subscriptions feed once signed in, or listed by hand).

## Watchlists and continue watching (live)
- [x] `scripts/watchlists.py`: reads each person's watchlist and continue watching from Netflix, Prime Video and JioHotstar websites (own browser profile, `scripts/.browser-profile`, gitignored), with TMDB art; writes `scripts/history/lists.json`.
- [x] Served at `/lists?who=` by `scripts/collect_feedback.py`; Guide rows use it, snapshot in `channels.js` as fallback; "Sign in again on the PC" tile when a site signs out.
- [x] Scheduled task "TV Guide watchlists" at 07:00 and 18:00 (runs when the PC is next on if missed).
- [ ] Netflix rows show only what its home page loads (about 11 per row); Prime watchlist capped at 30.
- [ ] If a site signs out: `python scripts/watchlists.py --login`, sign in, close the window.

## Together tab and shared apps
- [ ] Confirm which apps count as shared (no usable profiles). Current guess: Dropout, Nebula, Apple TV, Crunchyroll, ZEE5, SonyLIV.
- [x] Nebula: "New on Nebula" shows followed channels (Jet Lag, The Layover, City Beautiful, CityNerd, Day Pass, Extra History).
- [ ] Test Dropout and Nebula deep links (launchtest app); today they open the app with a search hint.

## Search
- [x] Search on the Guide (top-right tab): TMDB titles, details, "Watch on <app>" for where it streams in India. Uses the same TMDB key, packaged as `apps/guide/key.js` (gitignored).
- [ ] Stremio: test opening a title directly by IMDb id (launchtest app); today "Watch on Stremio" opens the app with a search hint.
- [ ] Check typing with the TV's on-screen keyboard (Done/Cancel keys).
- [x] Search is reachable from every tab: Up from the people tabs (6ad8048).
- [ ] When the TMDB key is rotated, rewrite `apps/guide/key.js` and reinstall the Guide.

## Recommendations
- [ ] Re-run `scripts/recommend.py` once history files and feedback exist.
- [ ] Dropout and Nebula are not in TMDB's India provider data; picks never point at them.

## Guide polish
- [ ] Check the glow highlight and speed on the TV (camera was offline when it was installed).
- [x] Shows and watchlists now come live from the PC (`scripts/watchlists.py`); the `channels.js` snapshot is only the fallback.

## Later / maybe
- [ ] History refresh, packaged (after this build is done): sign-ins shown on the TV where possible (QR or code from the Guide), while the PC's browser does the work in the background (Netflix and Prime history, YouTube cookies), then rebuild picks and reinstall. One command or Guide button.
- [ ] Android or Google TV box: Home button to the Guide, real deep links, Back returns to the Guide. Guide would be rebuilt as an Android app.
- [ ] Rotate the TMDB key.
- [ ] Delete `tools\tizen-studio-cli-old` (ask first).
