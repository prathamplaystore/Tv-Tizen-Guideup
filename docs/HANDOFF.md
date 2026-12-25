# Samsung Frame TV Channel Guide: full project handoff

Written 2026-12-02 from a cloud session ("Samsung Tizen TV custom launcher plan"). This file holds everything discussed so far: decisions, guides, options, open questions and next steps. Nothing is built yet. No code and no repository exist.

---

## 1. Goal

A simple "channel guide" launcher for the user's Samsung TV. Every channel is a show from a streaming service, a live sports event, or a live streamer. It should be easy to navigate across services, like channels of the old days, with better UX, and with minimal latency.

Original idea: strip out everything that makes the TV slow, or replace the OS or launcher. That is not feasible (see section 3). The plan became a Tizen web app launcher plus settings-level debloating.

---

## 2. Facts about the user and device

- **TV:** Samsung The Frame 2022, model series **LS03B**. Tizen 6.5. The web engine is probably Chromium 85-era. This is from memory, so confirm with `navigator.userAgent` in a test app.
- **Remote:** the Solar remote, which has limited buttons.
- **Host PC:** Windows desktop, LAN IP **192.168.68.67**.
- **Network:** `192.168.68.0/24`, router/gateway `192.168.68.1`.
- **`arp -a`** showed six devices on the LAN (.58, .59, .61, .62, .64, .65); two had real vendor MAC prefixes (.59, .62) and were TV candidates. **The TV's IP had not been identified yet.**
- **Probe to find the TV** (the TV must be fully on, not in standby). A Samsung TV usually answers `http://<ip>:8001/api/v2/` with JSON containing a model name and Tizen version. In PowerShell:

```powershell
foreach ($n in 58,59,61,62,64,65) { $ip = "192.168.68.$n"; try { $r = Invoke-WebRequest "http://${ip}:8001/api/v2/" -TimeoutSec 2 -UseBasicParsing; "$ip -> $($r.Content.Substring(0, [Math]::Min(300, $r.Content.Length)))" } catch { "$ip -> no response" } }
```

- **Region and services:** the user mentioned Hotstar (JioHotstar in India), YouTube, Netflix, and other streamers. Region is not confirmed (possibly India). Which services the household uses is **unconfirmed**.
- **Usage split:** sports is about 30% of the user's own watch time and about 10% of household viewing. The design must serve the whole household, with sports as one tab.

---

## 3. Feasibility findings

**Replacing or stripping Tizen is not feasible.** Firmware is signed, Secure Boot and Knox are enforced, and no public root or custom firmware exists for 2022 sets. Past community work:
- SamyGO modded much older, pre-Tizen Samsung TVs.
- Some early Tizen sets (about 2015-2017) were rooted through exploits since patched. Specifics were not verified.
- TizenBrew and similar tools use Developer Mode to run mods and userscripts. They do not remove system software.

**What is feasible:**
1. **Tizen web app (.wgt)** sideloaded via Developer Mode, optionally published through Samsung Seller Office.
2. **Autorun:** set the app as the autorun target (Autorun Last App) so the TV opens straight to the guide, skipping Smart Hub. **Caveat on the Frame:** wake behavior and Art Mode may interfere. Test this first.
3. **Settings-level debloat:** turn off Autorun Smart Hub, home-screen ads and promotions, Samsung TV Plus, Bixby and voice features, Ambient mode, and the analytics and privacy toggles. Hide removable pre-installed apps. Block telemetry and ad hosts at the router (Pi-hole or DNS rules), or keep the TV mostly offline except for streaming.
4. **External box alternative:** a Google TV Streamer or similar on the One Connect box. A custom Android launcher there gets real activity-stack behavior, reliable Back to the launcher, and ADB-based UI automation.

**Developer Mode setup:** on the TV open Apps, type `12345`, switch Developer Mode on, enter the PC's IP as host (`192.168.68.67`), and reboot. Install Tizen Studio. A Samsung certificate tied to the TV's DUID is required for sideloading.

**Frame-specific notes:** the Frame's processor is modest for a premium TV, so some sluggishness is hardware and cannot be fully removed. The Art Mode and motion sensor keep running regardless of the app.

---

## 4. Hard technical limits (be honest about these)

- **Cannot play streaming-service content in the launcher.** DRM means the launcher can only hand off to the installed app. Every channel change has an app cold-start delay.
- **Deep links are the biggest risk.** Launching another app by app ID, ideally straight to a title or episode, is inconsistent on Tizen and may be restricted for third-party launchers. Whether JioHotstar, Netflix and others support title-level links on this model is unknown. This is a Phase 0 test.
- **No API exposes "what is currently playing" in another app.** The launcher can know only: (a) what the user selected, (b) possibly which app is in the foreground (via Tizen app-context APIs, needing a privilege, unverified on this model), (c) time away from the launcher. It cannot know the current title, the autoplayed next episode, or the playback position.
- **Key presses go to the foreground app.** A background launcher cannot receive a long-press inside Netflix or Hotstar. Home and Back are system-reserved.
- **No screen reading or screenshots of another app on Tizen.** A "computer use" agent cannot work on the TV itself. It could work on an Android TV box over ADB.
- **Exit behavior is unknown.** After the show or when pressing Back in a streaming app, whether the user lands in the launcher or on Samsung's home depends on Tizen and each app. It may differ per app. Autorun applies only at power-on. This is a Phase 0 test.
- **Samsung's network remote protocol is unofficial** (WebSocket on ports 8001/8002). It can send keys and launch apps from a PC or phone, but could change with firmware updates.

---

## 5. Product concept

- **Channel = a show, a live sports event, or a streamer.** Examples: "Severance"-style series, a kids cartoon, a Twitch streamer, a YouTube live stream.
- **Virtual schedule:** for on-demand shows, generate a deterministic "what's on now" and "resume S2·E4" from the episode list, like FAST channels. Live items show real live status.
- **Instant feel despite handoff latency:**
  - Preload artwork and metadata so the guide never waits.
  - Instant visual feedback on channel change.
  - Honest "Opening X…" state with a cancel.
  - Remember the resume point per channel.
- **Remote-first:** D-pad only, number keys to jump, last channel, favorites. The Solar remote has limited buttons.
- **Household-first:** per-profile history and picks. Sports appears only as a tab for profiles that follow a team.

### Profiles
- Profiles: You, Partner, Kids, Guest (illustrative).
- Each profile has its own history and picks. Kids is a hard filter on channels (and hides channels whose app can't be locked down) with an optional time limit. Guest has no history or picks.
- **Auto-selection (requested by the user):**
  - Default to whoever used the TV in the last 1-2 hours.
  - Otherwise use a time-of-day default (for example Kids after school, You in the evening).
  - Show "Watching as You" on every guide screen. Holding Back opens the picker.
  - Adult profiles can have a PIN so Kids can't switch into them.
  - Optional presence signals (phone app or SmartThings presence). Whether the Frame 2022 can do this reliably is unverified (Phase 0 question).

---

## 6. UX research (summary, mostly trade and vendor sources)

- Viewers want one guide across services: Gracenote found 72% want a single consolidated program guide.
- The grid still works for live content (Sling's return to a grid; one blog comparing grid vs discovery EPGs, opinion only).
- People browse more by show or genre than by channel (Parks Associates, older data). This argues against a pure grid for on-demand.
- Bad discovery costs subscribers: about 36% of viewers surveyed reported canceling a service over a bad app experience.
- Reasons help: rows that explain why a title appears build trust ("Because you watched X").
- 10-foot UI rules (Amazon, Apple, Android): low density, large focus states, instant feedback on channel changes, and browsing the guide while the current program keeps playing.
- Netflix's 2025 TV redesign removed the sidebar, enlarged tiles, and added mood-style search ("something funny and upbeat"). No evidence of a shipped shuffle or channel-surf mode.
- No rigorous head-to-head test of grid vs rows vs lean-back layouts was found. Treat ratings as judgment, not data.

Sources:
- https://www.streamtvinsider.com/content/frustrated-fragmentation-streaming-viewers-want-single-tv-guide
- https://variety.com/vip/streaming-user-interface-consumer-survey-1235631524
- https://www.streamtvinsider.com/technology/what-viewers-say-about-tv-app-user-experience
- https://programminginsider.com/41-of-viewers-churn-streaming-redesigns-still-miss-discovery/
- https://recordlivestream.blogspot.com/2026/03/grid-vs-modern-epg-ui-what-works-best.html
- https://developer.amazon.com/docs/fire-tv/design-and-user-experience-guidelines.html
- https://developer.apple.com/design/human-interface-guidelines/live-viewing-apps.md
- https://www.androidauthority.com/netflix-tv-app-redesign-3449668/

---

## 7. Layout options (drawn side by side in the second wireframe page)

| Option | Description | Strength | Weakness |
|---|---|---|---|
| **A. Full grid** | Channels down, time across | Best for live sports and a linear feel | Dense; the time axis is partly invented for on-demand |
| **B. Channel strip + big preview** | Large preview with a row of channel tiles, Now line and progress | Low density, fast surfing, low build effort | Little overview of the evening |
| **C. Shelves** | Netflix-style rows by theme | Best for discovery | No channels; live is one row among many |
| **D. Tonight-first hybrid** | One pick, a Continue list, a mini channel row, full guide one press away | Fits mixed household use | Two systems to design and maintain |
| **E. Mood-first** | Pick mood and time, get 3 picks, or shuffle | Cuts choice paralysis | Depends entirely on recommendation quality; weak for live |

Judgment ratings (not measured): A strong for live sports and weak for discovery; B easy to build and good for on-demand; C strongest for discovery and weakest for live; D good all-round but higher build effort; E good only if the model is good.

**Decision: the user chose Option B for the MVP.** Longer term, my suggestion was D as the home screen built on B's strip, with A (grid) one press away for live sports.

---

## 8. MVP scope (Option B, no mood or discovery)

**In**
- Option B screen: big preview with a channel strip beneath; Left/Right to move, OK to open.
- Channels the user adds: search a title in the launcher, "Make a channel", choose the service. Reorder and delete.
- Launch the right app with a deep link where one works. Where not, open the app and show a "search for X" hint.
- Own log: last opened and "resume S2·E4" text so the Now line isn't empty.
- Autorun as the launcher, with Frame wake behavior tested.
- Static artwork in the preview (no trailers yet, to protect speed).

**Out for now**
- Mood, discovery, recommendations, history imports.
- The full grid, sports hub, share-to-guide, key macros.
- Profiles (suggested for v1.1; one shared list first). The user had asked for profile auto-selection, so reconsider whether to include a minimal version early.

**Backend:** almost none. A small cloud function or plain config file holds the channel list and fetches TMDB art, so the TMDB key stays off the TV.

**Done means:** guide visible within about 3 seconds of waking the TV; channel-change feedback under about 0.1 seconds; each top channel reaches content within the streaming app's own start time, with failures logged.

---

## 9. Phases

**Phase 0: feasibility spike (1-2 weeks) on the actual TV**
- Find the TV's IP (section 2). Enable Developer Mode. Install Tizen Studio. Get a Samsung certificate. Run a hello-world .wgt.
- Check the real Chromium version via `navigator.userAgent` and lock the feature set to it.
- Test autorun: can the app be the autorun target, and what happens after waking from Art Mode?
- Test foreground-app detection via Tizen app-context APIs.
- Launch Netflix, YouTube, Prime, Disney+, JioHotstar and Twitch by app ID, and test deep links to specific titles. Record which services support title-level links.
- Test exit behavior: after Back at the app root or the end of an episode, does it return to the launcher or to Samsung's home?
- Measure cold-start time per app.

**Phase 1:** Option B UI with mock channels. Measure boot-to-guide time and channel-change feedback.
**Phase 2:** real channels, deep links, and the own-log "resume" text.
**Phase 3:** polish, then use it daily for a couple of weeks before adding anything from the "Out" list.

---

## 10. How shows become channels (and the JioHotstar question)

- Hotstar (JioHotstar in India) has no public catalog API for third parties.
- Channel creation, in order of reliability:
  1. **User adds it:** search a title, choose "Make a channel".
  2. **Metadata sources:** TMDB watch-provider data (lists services per region, JioHotstar included for India; can be incomplete for regional shows). JustWatch has no official API.
  3. **History suggests candidates** once there is data ("opened 6 times, make it a channel?").
  4. **Recommendations propose new ones** (post-MVP).
- Long-running Indian TV serials (1,000+ episodes) are poorly covered in TMDB. Use "latest episode" or "continue" instead of a precise schedule.
- Region and rights vary by country and week.

### Adding a show when the user is inside a streaming app
The user asked for a long-press shortcut inside any app, with automated navigation where deep links fail. As described it cannot work (section 4). Alternatives:

| Approach | How | Reliability |
|---|---|---|
| Share to Guide (phone) | Share the show from the phone app; the link goes to the launcher, which saves the channel and deep link | Good if the share link maps to a TV deep link; test per service |
| Browser bookmarklet or extension | Saves the title URL from a service's website | Good for services with a website |
| Add inside the launcher | Search, then "Make a channel" | Good |
| Recorded key macro | Record a key sequence once (Home, Search, type, OK) and replay via Samsung's network remote protocol | Fragile and blind; last resort |
| Android TV box + ADB | Real screenshots, UI inspection and scripted input | Strong, but needs another device |

Automating an app's UI is a gray area in some services' terms. Keep credentials out of any macro and expect breakage when apps update.

---

## 11. Viewing flow and exit behavior

Flow: launcher shows the channel, the user selects it, the TV opens the installed app (deep link or app home), the show plays, and then:
- The streaming app takes over. At the end of an episode it autoplays or shows its own end screen. The launcher cannot interrupt.
- Back at the app root probably leaves the app, but where it lands is unverified (Phase 0).
- The launcher can log time between launch and return as a rough watch-time estimate.
- Mitigations: test each app; make "open the guide" a predictable button; on Android TV the activity stack returns to the launcher reliably.
- An optional "Return to guide" post-show screen was offered in wireframes but not drawn.

---

## 12. Recommendation and discovery server (post-MVP)

**Desired:** an online or home server giving recommendations to watch and to discover new content, by mood, genre and time of day, using history from YouTube and streamers like Netflix.

### Data reality
| Source | Access | Notes |
|---|---|---|
| YouTube | Google Takeout `watch-history.json` | The Data API no longer exposes watch history. Manual import, lags. |
| Netflix | "Download your personal information" and viewing-activity CSV | No API. Scraping is against terms. |
| Others | Data-export or privacy requests | Vary in detail and delivery time |
| Trakt, Letterboxd | Real APIs | Good optional sources |
| Twitch | API for follows and live status | Past watch time not exposed |
| The launcher itself | Full access to what it opens | The only live signal |

Because the launcher can't see inside a running app, watch time is approximate. A thumbs up/down after viewing adds a clean signal.

### Architecture
- TV app fetches one precomputed payload (tonight's picks, mood rows) and renders from cache. It never waits on the model.
- Ingest service imports exports and normalizes to catalog IDs (TMDB as backbone).
- Catalog store: titles, genres, runtimes, synopses, embeddings, service and region availability. Postgres with pgvector is enough for one household.
- Recommender, run on a schedule:
  1. Content-based similarity (embeddings of synopsis and genre) against history.
  2. Context re-ranking: time of day, day of week, mood, available time, who's watching.
  3. Availability filter: subscribed services plus live sports now.
  4. Discovery quota: roughly 1 in 5 picks outside usual taste.
- Mood layer: an LLM maps phrases like "something light, 30 minutes" to filters and a ranking prompt, operating on the cached catalog so it doesn't invent titles.
- Hosting: small cloud service (serverless plus Postgres) or a home server. Cloud is easier to start; home keeps data on the home network. **The user has not chosen.**

### TV surfaces
"Tonight" channel at the top, mood chips (Cozy, Laugh, Focus, Wind-down, Surprise me), a Discover row with reasons ("Because you watched X"), and a thumbs up/down on the channel banner.

### Phases
A: ingest YouTube Takeout and one more export and explore data completeness. B: catalog, embeddings, taste profile. C: context re-ranking tested on a web page first. D: wire picks into the guide. E: feedback loop and discovery quota tuning.

### Risks
Privacy (viewing history is sensitive: keep it single-household, encrypted and deletable; don't send raw history to third parties unless comfortable), export staleness, and rights data changing weekly.

---

## 13. Sports specifics

- Sports is a profile-dependent tab, not the default view.
- Sports hub shows: Live now (score, clock, service chip, channel number), Starting soon, Following (teams, sports), optional spoiler-safe mode, and a Remind banner.
- Hard part: a reliable live schedule and streaming-rights data per region and week. Which service carries a match can change.
- Channels could be at sport level ("Football") with followed teams pinned, or per competition. Undecided.
- Live status for streamers (Twitch, YouTube) is easier via their APIs.

---

## 14. Wireframes

Both pages are private artifacts, owned by the user.
1. **Channel Guide Wireframes**, 6 screens: https://claude.ai/artifact/5GooCYydh2VwtViL97hSm9
   Who's watching (with auto-selection notes), Guide ("For You"), Mood and discover, Sports tab, Handoff to the streaming app, Channel banner and number entry. Also a Solar remote mapping and open questions. The guide here is the grid layout (Option A), so it should be redrawn for Option B.
2. **Guide Layout Options**, options A to E side by side plus a comparison: https://claude.ai/artifact/LZTr7wzX6pRUGKwW8eDyww

The page sources are now in this repo: `docs/Channel Guide Wireframes.html` and `docs/Guide Layout Options.html`.

---

## 15. Decisions made so far
- Do not try to replace or strip the TV firmware. Build a Tizen web app launcher plus settings-level debloat.
- Build for the household, not just the user. Sports is one profile-dependent tab.
- MVP uses **Option B** and excludes mood and discovery.
- Profile auto-selection wanted (details in section 5), timing relative to the MVP is open.
- **2026-12-05: move streaming to an external Android TV / Google TV box with our own launcher** (user is ordering one). The Samsung keeps Art Mode, Samsung TV Plus and Samsung Experience Plus, behind NextDNS. The Tizen launcher continues as the interim build until the box arrives; the Option B design carries over to an Android TV app. Reasons: Tizen can't replace the home screen, close apps (appmanager.kill needs a partner certificate) or show per-app usage, and deep links are limited. Android TV can.

## 16. Open questions
- Which streaming services does the household use, and which does each person watch most?
- Which region is the user in (India?) and therefore which metadata sources are reliable?
- The first five or so MVP channels and their services (needed to plan the Phase 0 deep-link tests).
- Household members and whether a Kids profile is wanted at launch.
- Should shared "Us" or "Family" picks blend profiles or use whoever started the session?
- Sports: which leagues and services, and is a reliable live schedule available?
- Sport-level channels vs competition-level channels?
- Self-hosted home server vs small cloud service for the recommender?
- Which TV IP is it (probe `.59` and `.62` first)?

## 17. Immediate next steps
1. Run the probe in section 2 with the TV fully on, and identify the TV's IP.
2. Enable Developer Mode on the TV (host `192.168.68.67`), reboot, install Tizen Studio, create a Samsung certificate.
3. Create and sideload a hello-world .wgt.
4. Work through the Phase 0 checklist in section 9 and record results.
5. Redraw the guide screen as Option B for the MVP wireframe.

## 18. Session mechanics (for the record)
- The user ran `claude --teleport` with the cloud session locally. Whether it worked, given that the session has no git repository, is unknown.
- The Claude desktop app on the PC listed a `Projects` folder under Remote Control, but cloud sessions could not use it (reason `not_available`, likely an out-of-date app on Windows). The cloud container never had access to the user's home network.

---

## 19. Phase 0 results (local session, from 2026-12-02)

### TV identified (2026-12-02)
Probed `http://<ip>:8001/api/v2/` from the PC. Only `192.168.68.62` answered:

| Field | Value |
|---|---|
| IP | **192.168.68.62** (wireless) |
| Name | "The Idiot Box" |
| Model | `QA55LS03BAKLXL` (55" Frame 2022, internal `22_PONTUSM_FTV`) |
| Country | **IN** (India confirmed), language en_GB |
| Resolution | 3840x2160 |
| Developer Mode | **Already on**, developer IP `192.168.68.67` |
| DUID/UDN | (redacted) |
| Remote API | v2.0.25, token auth supported |

This settles two open questions: the TV's IP is `.62`, and the region is India. `.59` did not answer, so it is not the TV.

Next: install Tizen Studio (if needed), `sdb connect 192.168.68.62`, create a Samsung certificate and run a hello-world .wgt.

### Tizen Studio and sdb (2026-12-02)
- Tizen Studio 6.1 CLI is installed at `tools/tizen-studio` (gitignored). The repo moved to `C:\Projects\tv-tizen-revamp` because Tizen tools break on paths with spaces.
- `sdb connect 192.168.68.62` works and connects on port 26101. Capabilities: profile `tv`, platform 6.5, armv7 32-bit, `can_launch:tv-samsung`.
- **Certificate DUID** comes from `sdb shell 0 getduid` (needed for the Samsung certificate; not recorded here).

### Streaming app IDs installed on the TV (for Phase 0 launch and deep-link tests)
| App | App ID |
|---|---|
| Netflix | `org.tizen.netflix-app` |
| YouTube | `9Ur5IzDKqV.TizenYouTube` (also `com.samsung.tv.cobalt-yt`) |
| YouTube Kids | `com.samsung.tv.cobalt-ytkids` |
| YouTube TV | `com.samsung.tv.cobalt-yttv` |
| Prime Video | `org.tizen.primevideo` |
| JioHotstar | `fiZNCxMH9Y.Hotstar` |
| JioCinema | `KCKrPXpbAS.JioCinema` |
| ZEE5 | `wKDM33Rods.ZEE5` |
| SonyLIV | `EUKHUxrGQA.SonyLIV` |
| Apple TV | `com.samsung.tv.aria-video` |
| Spotify | `rJeHak5zRg.Spotify` |
| Samsung TV Plus | `com.samsung.tv.tvplus` |
| Internet (browser) | `com.samsung.tv.knox-browser` |

Not installed: Twitch, Disney+ (standalone).

### Toolchain rebuilt and certificate created (2026-12-02)
- The CLI-only Tizen Studio could not install the Samsung certificate extension, which depends on the IDE (Eclipse) plugin system. Tizen Studio 6.1 **IDE** edition is now installed at `tools/tizen-studio`, with data at `tools/tizen-studio-data`. The old CLI install is in `tools/tizen-studio-cli-old`, waiting to be deleted. A standalone Temurin Java 8 sits in `tools/jre8` (the package manager needs Java 8 and breaks under Java 17).
- Lesson: never run the Tizen package manager on the JDK bundled inside the same install. A self-update replaces that JDK mid-run and corrupts it.
- Installed extensions: Samsung Certificate Extension, TV Extensions 10.0 (Web app development, Tools, Resources; the Emulator came along too).
- **Samsung certificate profile `frame-2022`** (active), for this TV's DUID. The files live outside the repo in the user's `SamsungCertificate\frame-2022\` folder (author.p12, distributor.p12). The passwords are the user's and are not recorded here.
- Hello-world app at `apps/hello` (shows the user agent, Chromium version, screen size and remote key codes). Package and sign it with:
  `tools\tizen-studio\tools\ide\bin\tizen.bat package -t wgt -s frame-2022 -o C:\Projects\tv-tizen-revamp\build -- C:\Projects\tv-tizen-revamp\apps\hello`
  This produces `build\Hello Frame.wgt` (signed). It is not installed on the TV yet.

### Hello world on the TV (2026-12-04)
- `tizen install` of the signed `.wgt` succeeded on the first try (about 10 s). The Samsung certificate profile `frame-2022` is accepted by the TV. No separate certificate push was needed.
- `tizen run -p TvRvmpHelo.hello` launched it. **Phase 0 milestone "hello-world .wgt runs on the TV" is done.**
- Install: `tizen.bat install -n <file>.wgt -s 192.168.68.62:26101 -- <dir>` (a file name without spaces is safest). Run: `tizen.bat run -p TvRvmpHelo.hello -s 192.168.68.62:26101`.
- **Browser engine confirmed: Chromium 85.0.4183.93** (UA: `Mozilla/5.0 (SMART-TV; LINUX; Tizen 6.5) AppleWebKit/537.36 (KHTML, like Gecko) 85.0.4183.93/6.5 TV Safari/537.36`). There is no `Chrome/` token in the UA, so parse the bare version number. Lock the feature set to Chromium 85.
- **Web viewport: 1920x1080 at devicePixelRatio 1**, even though the panel is 4K. Design the UI at 1080p.
- Remote keys seen without registration: Up 38, Right 39, Down 40, Left 37 (Back is 10009 and exits the app). Media, channel, number and color keys must be registered with `tizen.tvinputdevice.registerKey` before the app receives them.

### Solar remote key map (2026-12-04, hello app with all keys registered)
| Button | keyCode | Name | Notes |
|---|---|---|---|
| Up / Right / Down / Left | 38 / 39 / 40 / 37 | arrows | Delivered without registration |
| OK (center) | 13 | Enter | |
| Back | 10009 | Back | Delivered without registration; the app decides what it does |
| Play/Pause | 10252 | MediaPlayPause | Needs `registerKey` |
| Channel up / down (right side of rocker) | 427 / 428 | ChannelUp / ChannelDown | Needs `registerKey` |
| Volume up / down (left side of rocker) | 447 / 448 | VolumeUp / VolumeDown | Registering these **steals volume from the TV**: never register them in the launcher |
| 123 / color button | - | - | Opens the system overlay; the app gets nothing |
| Home, mic, power, Netflix, Prime, Hotstar, TV Plus, top-right button | - | - | System-reserved or not tested |

**Design implications for the launcher**
- Channel up/down is a perfect fit for channel surfing (next and previous channel). Make it the primary surf control alongside Left/Right.
- Play/Pause can act as "open now" or a quick action (for example, resume the last channel).
- **No number keys reach the app**, so drop "type a channel number" from the MVP (it is in the wireframe). Use favorites and last-channel instead.
- Register only the keys we use (MediaPlayPause, ChannelUp, ChannelDown). Never register the volume keys.

### Network remote from the PC (2026-12-05)
- `scripts/tvremote.py` sends keys over `wss://192.168.68.62:8002` (Samsung remote API) and can launch apps (`--launch <appId> [--meta ...]`). Paired on first run; token in gitignored `scripts/.tv-token`.
- Tested: 4x KEY_DOWN + 3x KEY_UP moved focus in Launch Test as expected.
- Plan: old Pixel running IP Webcam as the camera, so Claude can run on-screen tests (keys + snapshots) during sessions the user approves.

### Launch and deep-link tests (2026-12-05, run by Claude with network remote + Pixel camera)
| App | Opens from our app | Deep link to content | Profile picker on cold start | Notes |
|---|---|---|---|---|
| YouTube | Yes, ~0.1-1.1 s to take over | **Works**: `launchAppControl` with data `PAYLOAD=["#play?v=<id>"]` plays the video directly | Sometimes (first launch after a while). When shown, it **swallows the link**. Otherwise plays in the **last-used profile** (tested guest and the user's profile) | `ed.apps.launch` DEEP_LINK over the network remote did nothing. DIAL `/ws/apps/YouTube` exists but returns 403 to a plain POST. |
| Netflix | Yes, ~0.8 s | **No**: `m=...catalog/titles/movie/<id>&source_type=4` (api-global and api), `m=https://www.netflix.com/watch/<show or episode id>&source_type=4`, raw `https://www.netflix.com/watch/<id>` and a netflix.com/title URL all land on Netflix home, warm or cold (cold: after the profile picker) | Yes, every cold start | Fallback: open app + "search for X" hint. Back doesn't exit Netflix; KEY_EXIT does. On Android TV, `/watch/<id>` intents are reported to work. |
| JioHotstar | Yes | Accepted (view URL), but only the home page was tested; a real show URL is still needed | Yes ("Who's watching?") | |
| Prime Video | Yes | Not tested (no valid title id) | Yes | |
| Others | Not yet tested on camera | | | |

**Exit behavior:** Back out of YouTube goes video -> YouTube home -> menu -> profile picker -> **Samsung Smart Hub**, not our launcher. Launch Test's "returned after N s" log only means it became visible again (including when relaunched), so it is not proof of return.

**Profiles:** no app exposes a public "open as profile X" parameter. Our Tizen app cannot send keys into another app, so it can't pick the profile either. Implications: YouTube links work as long as the household's last profile is acceptable; Netflix/Hotstar/Prime need the user to pick a profile. On the Android TV box, ADB key events could press OK on the picker (fragile, but possible).

### Phase 1 guide on the TV (2026-12-05)
- `apps/guide` (`TvRvmpGuid.guide`): Option B screen with 8 mock channels (`channels.js`). Checked on the TV with the camera: renders correctly at 1920x1080, script ready in ~300 ms, Channel Up/Down and Left/Right surf with instant focus change, YouTube channel deep-links straight into playback, non-deep-link channels show "Opening X… In X, search for <title>" for 1.8 s before launching, Back cancels, last channel is remembered across relaunches.
- Not yet measured: boot-to-guide from TV power-on / Art Mode wake with Autorun Last App.

### Phase 2 guide: real channels and YouTube (2026-12-05)
- `channels.js` now holds 33 real channels read off the TV: each profile's in-progress shows (100s first person, 200s second person), top 5 YouTube subscriptions each (300s / 400s), watchlists per app and profile (500s; the second person's Prime list was empty, and neither profile had anything in progress on Prime), and TV Plus / Experience Plus / Spotify (600s). Each channel has `who` (profile to pick) and an optional `hint`. These lists are a snapshot and need refreshing by hand.
- **YouTube channel link confirmed:** `PAYLOAD=["#/browse?c=<channelId>"]` opens the channel page (tested with CommBoxTV from Launch Test and Smosh Games from the Guide). `#play?v=<id>` still plays a video.
- YouTube channels (`kind: 'yt'`, `cid`) fetch the public uploads feed at runtime with no API key: `feeds/videos.xml?playlist_id=UULF<id without UC>` (long-form only, no Shorts), falling back to `channel_id=<id>` with `/shorts/` links filtered out. The TV app can fetch it cross-origin (checked on the TV); the browser preview goes through `scripts/devserver.py`, which proxies `/ytfeed`. Results are cached in localStorage for 20 min.
- OK on a YouTube channel opens a picker: the 5 latest videos (thumbnail, age, views) plus "Open channel". Checked on the TV with the camera.
- Correct channel IDs differ from the obvious handles: WAN Show is `UCVlfe3MRSCZSeIWByrWHhkg` (`@TheWanShow` is an unrelated 2010 channel); WVFRM Podcast is `@Waveform` (`UCEcrRXW3oEYfUctetZTAWLw`), not `@WVFRM`.
- **GROUP launch does not return to the launcher (tested 2026-12-05).** Launching with `new tizen.ApplicationControl(op, null, null, null, data, 'GROUP')` works, but closing the app still lands on Smart Hub: YouTube Back leaves it running hidden; YouTube Exit terminates it (`running:false` on `:8001/api/v2/applications/<id>`) and still shows Smart Hub; Netflix Exit shows Smart Hub. Reverted to plain launch.

### Recommendations (2026-12-05)
- `scripts/recommend.py` builds `apps/guide/recs.js` on the laptop: taste seeds (`scripts/taste.json`) plus optional history in `scripts/history/` (gitignored: Netflix CSVs, Prime title lists, YouTube Takeout, TV feedback) -> TMDB recommendations, scored by weighted seed overlap, filtered to titles streaming in India on installed apps (TMDB watch providers, region IN). Key in `scripts/.tmdb-key`, cache in `scripts/.tmdb-cache.json` (both gitignored). The key never goes into the app.
- Guide channels 701 / 801 (picks for each person), 901 Watch together open a picker; OK opens the app with a "search for" hint; Right shows Watched·liked / Watched·didn't like / Not interested. Feedback hides the pick on the TV and queues for `scripts/collect_feedback.py` (laptop :8766). Checked on the TV with the camera.
- Open: Windows has no inbound firewall rule for Python yet, so TV->laptop feedback sync is blocked until one is added (needs the user's OK). Dropout and Nebula are not covered (not in TMDB).
