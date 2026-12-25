# tv-tizen-revamp

Custom "channel guide" launcher (Tizen web app) for a Samsung The Frame 2022 (LS03B, Tizen 6.5).

Full context, decisions, limits and open questions: [docs/HANDOFF.md](docs/HANDOFF.md). Read it before starting work.

## Current state
- Nothing built yet. MVP = Option B (big preview + channel strip), no mood/discovery.
- TV found: **192.168.68.62**, QA55LS03BAKLXL, region IN, Developer Mode already on (host 192.168.68.67).
- Tizen Studio 6.1 IDE installed at `tools/tizen-studio` (gitignored), Java 8 in `tools/jre8`. Samsung cert profile `frame-2022` is active. Repo lives at `C:\Projects\tv-tizen-revamp` (no spaces: Tizen tools break on paths with spaces).
- Wireframe sources: `docs/*.html`.
- Hello-world runs on the TV (Phase 0 step done). Remote key map is in HANDOFF section 19: surf with ChannelUp/Down (427/428), no number keys, never register volume keys.
- Debloat done (settings, junk apps removed, NextDNS on the TV): see docs/DEBLOAT.md.
- Direction (2026-12-05): streaming moves to an Android TV box with our own launcher once it arrives; the Tizen launcher is the interim build. See HANDOFF section 15.
- Never run anything that changes or appears on the TV without telling the user first. See HANDOFF sections 9 and 17.

## Rules
- Repo is PUBLIC. Household data (names, watch history, picks, addresses) lives only in the gitignored files listed in README "Your own data stays local"; edit the `*.sample.*` twins for anything committed. No device IDs, MACs, emails or personal paths in tracked files.
- Never commit Samsung certificates, keystores or API keys (TMDB key stays server-side, off the TV).
- The TV runs **Chromium 85** (confirmed). No JS/CSS features newer than Chromium 85. Design at a 1920x1080 viewport (DPR 1).
- Debloat plan and app scan: [docs/DEBLOAT.md](docs/DEBLOAT.md). Never uninstall or modify `org.tizen.*`, `com.samsung.*` or anything on its "Never touch" list. Uninstalls happen only with the user's OK, one batch at a time.
- Allowed without asking: read-only `sdb` queries (`devices`, `capability`, `shell 0 getduid`, `shell 0 applist`). Anything else on the TV (install, uninstall, launch, key sends, settings): ask first.
