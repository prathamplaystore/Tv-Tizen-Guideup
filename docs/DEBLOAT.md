# Debloat plan: Samsung Frame 2022 (QA55LS03BAKLXL, Tizen 6.5)

Scan taken 2026-12-04 over `sdb` (read-only: `sdb shell 0 applist`). Nothing on the TV was changed. Raw list: [scan/applist-2026-12-04.txt](scan/applist-2026-12-04.txt) (501 apps and services).

Without root we cannot stop Samsung's built-in services. We can:
1. Switch most of them off in **Settings** (biggest win, fully reversible).
2. Cut their traffic with a **DNS blocklist** at the router.
3. **Uninstall store-format apps** we don't use over `sdb` (reversible: reinstall from the Apps store, or reset Smart Hub).
4. Keep Smart Hub's home screen out of the way with **Autorun Last App** plus our launcher (later).

---

## 1. What the scan found

### Ads, tracking and recommendation services (system, cannot uninstall)
These are `com.samsung.*` / `org.tizen.*` system apps. Settings and DNS blocking are the only levers.

| Group | App IDs |
|---|---|
| Ads | `com.samsung.tv.adagent-service`, `com.samsung.tv.coba.adagent`, `com.samsung.tv.targeted-ad-service`, `com.samsung.tv.adplayer`, `com.samsung.tv.ad-web-framework`, `adplatform.ADPlayer` |
| Viewing tracking (ACR) | `com.samsung.tv.acr`, `com.samsung.tv.iacr` |
| Analytics and inference | `com.samsung.tizen.samsung-analytics`, `com.samsung.tv.activity-inference-service`, `com.samsung.tv.context-aware-*` (5 services) |
| Recommendations and nudges | `com.samsung.tv.utterance-recommender-*`, `com.samsung.tv.tvkey-preview`, `com.samsung.tv.AccountNudgeService`, `com.samsung.tv.spotlight-ss` |
| Voice assistants | Bixby (`bixby-*`, `wakeup-engine-bixby`, `mybixby`), Alexa (`alexa-*`, `wakeup-engine-alexa`), Google Assistant, `farfieldvoice`, `ondevice-voice` |
| Samsung TV Plus | `com.samsung.tv.tvplus`, `com.samsung.tv.tvPlusDeeplinker` |
| Notifications | `notification-app`, `notification-serviceapp`, `coba.home-notification`, `iot-service-notification(-v2)` |

### Store-format apps (third-party style IDs, usually uninstallable)
| App | App ID | Suggestion |
|---|---|---|
| JioHotstar | `fiZNCxMH9Y.Hotstar` (+ `fiZNCxMH9Y.service`) | Keep |
| YouTube | `9Ur5IzDKqV.TizenYouTube` | Keep |
| JioCinema | `KCKrPXpbAS.JioCinema` | **Keep** (user decision 2026-12-05) |
| ZEE5 | `wKDM33Rods.ZEE5` (+ `.service`) | **Keep** (user decision 2026-12-05) |
| SonyLIV | `EUKHUxrGQA.SonyLIV` | **Keep** (user decision 2026-12-05) |
| FanCode (sports) | `0KIXYIdUgJ.FanCode` | **Keep** (user decision 2026-12-05) |
| Crunchyroll | `OGLLvqej7u.CrunchyrollWebApp` (+ `.service`) | **Keep** (user decision 2026-12-05) |
| Stremio | `IkWsFHtOY9.Stremio` (+ `StremioService`) | **Keep** (user decision 2026-12-05) |
| Emby | `vYmY3ACVaa.emby` (+ `.service`) | **Keep** (user decision 2026-12-05) |
| Nebula | `PFpUF2pEzm.nebulasmarttv` | **Keep** (user decision 2026-12-05) |
| Dropout | `MjdLQbVh6K.Dropout` | **Keep** (user decision 2026-12-05) |
| VZY | `Svk3JmqSwF.vzyoneprod` | **Keep** (user decision 2026-12-05) |
| Spotify | `rJeHak5zRg.Spotify` (+ `SpotifyService`, `ContinueWatchingService`) | **Keep** (user decision 2026-12-05) |
| YogiFi (two copies) | `wB9oiqltaV.YogiFi`, `4vL8kV7EBL.YogiFi` | **Removed** 2026-12-05 |
| Amazon Alexa | `AQKO41xyKP.AmazonAlexa` | **Removed** 2026-12-05 |
| Samsung Experience Plus | `MR1fLJV4w5.SmartTVShop` | **Keep** (user uses its free live TV, 2026-12-05) |
| Smart STB | `BqyAmbj01d.SmartSTB` | **Removed** 2026-12-05 |
| Apple TV background services | `30IKH0OX8U.tilesservice`, `.cwservice`, `.TestBGService` | **Keep** (Apple TV kept, user decision 2026-12-05) |
| e-Manual | `h6D3hH79er.emanual` | Optional |
| Security Center | `J9fZJDMi1v.SecurityCenter` | Keep for now |
| Privacy Choices | `tv6pbVMQFF.PrivacyChoices` | **Keep** (the privacy settings screens use it) |
| web-account-extension, cmsWebApp, 2022.SmartTV.Pontus | `ZODRT12q2l.*`, `WykOS4t4F0.*`, `2022ePop01.*` | **Keep** (purpose unclear, possibly system) |
| Hello Frame (ours) | `TvRvmpHelo.hello` | Keep |

Prime Video, Netflix, Apple TV and the YouTube variants are system-format (`org.tizen.*`, `com.samsung.tv.cobalt-*`) and stay.

---

## 2. Settings checklist (do this first, with the remote)

Menu names are for 2022 Tizen 6.5 sets and may differ slightly. Tick each when done.

**Privacy and ads** (Settings > General > Terms & Privacy, or Settings > Support > Terms & Privacy)
- [x] Viewing Information Services: **off** (this is ACR, which recognizes what's on screen). Done 2026-12-04. Two Art curation prompts kept on by choice (Art Mode suggestions, not ACR).
- [x] Interest-Based Advertisement: **off** (done 2026-12-04; the Art Store terms and Art Store curation stay ticked)
- [x] Voice Recognition Services: covered by Voice Wake-up off (not on this firmware's Terms & Privacy screen, which only has 4 tick boxes: Viewing Info, Interest-Based Ads, Art Store T&C, Art Store Curation. Handle it under Voice below.)
- [x] Any "Smart Hub Terms & Policy" marketing or "Personalized content" toggles: **off** (none exist on this firmware) (keep the core Smart Hub terms accepted, or apps stop working)

**Start-up behavior** (Settings > General > Smart Features)
- [x] Autorun Smart Hub: **off** (called "Start with Smart Hub Home" under Start Screen Options on this firmware)
- [x] Autorun Last App: **on** (later this boots straight into our launcher)
- [x] Autorun Samsung TV Plus: **off** (done 2026-12-05)

**Voice** (Settings > General > Voice)
- [x] Voice Wake-up: **off** (done 2026-12-05)
- [x] Voice Assistant: this firmware forces Bixby or Alexa. Pick **Bixby** (built in; the Alexa store app is on the removal list) with wake-up off

**Notifications and extras**
- [ ] Notifications: **skipped** (no setting found on this firmware; low impact)
- [ ] Settings > Support > Software Update > Auto Update: your call. **Keeping it on** is safer for security. **Off** avoids surprise changes that could affect Developer Mode or our launcher. Suggestion: leave it on for now.

---

## 3. DNS blocklist (NextDNS, TV only) — set up 2026-12-05

- **Chosen:** NextDNS on the TV only (free tier, 300k queries/month). Router and other devices untouched.
- **NextDNS profile:** Linked IP mode (the TV can't do DNS-over-TLS/HTTPS). Privacy: NextDNS Ads & Trackers Blocklist, Native Tracking: Samsung, Block Rotating Ad Domains on, Block Disguised Third-Party Trackers on, Allow Tracking Links on. Logs on.
- **TV:** Settings > General > Network > Network Status > IP Settings > DNS Setting: Enter manually, DNS Server = the profile's first Linked IP DNS server (45.90.28.x). IP Setting stays automatic.
- **Checked:** Samsung TV Plus / Experience Plus live channels and YouTube still play.
- **Confirmed in Logs 2026-12-05:** blocked `tvp-ads-log.samsungads.com`, `catalyst/tvx/rtb.adgrx.com` (Amagi ad tracking for TV Plus). Allowed and needed: `cdn.samsungcloudsolution.com` (Smart Hub/Apps), `sis-global.prod.samsungtv.plus` (TV Plus channels). `aibixby.com` stays allowed (user uses Bixby voice search). `samsungqbe.com` not blocked. `ad.doubleclick.net` was let through (purple) and the user blocked it by hand in NextDNS.
- **Watch:** monthly query count (free tier limit); ACT can change the home IP, which unlinks it and silently stops filtering. Re-link with the update link under Linked IP > advanced options.
- **Undo:** set DNS Setting back to Obtain automatically.
- If an app breaks: find the red entry in NextDNS Logs at that time and Allow it.

## 4. `sdb` uninstall (only with your OK, one batch at a time)

- **`sdb`/`tizen uninstall` only removes apps we installed ourselves.** Tried 2026-12-05 on YogiFi x2, Amazon Alexa, Smart STB: all returned "can not uninstall app". Store and preinstalled apps must be deleted on the TV: Apps > Settings (gear) > pick app > Delete (greyed out = preinstalled, cannot remove).
- Removed 2026-12-05 by the user on the TV (verified gone from applist): `wB9oiqltaV.YogiFi`, `4vL8kV7EBL.YogiFi`, `AQKO41xyKP.AmazonAlexa`, `BqyAmbj01d.SmartSTB`.
- Only store-format IDs from the table above. **Never** `org.tizen.*`, `com.samsung.*`, `com.samsung.tizen.*`, `samsung-*`, or anything marked Keep.
- Recovery: reinstall from the Apps store, or Settings > Support > Device Care > Self Diagnosis > Reset Smart Hub (this also removes our sideloaded apps; reinstall via `tizen install`).

## Never touch (agent safety list)
- Any app ID starting with `org.tizen.`, `com.samsung.`, `com.samsung.tizen.`, `com.samsung.ep`, `samsung-`, or without a 10-character store prefix.
- Art Mode and Ambient: `org.tizen.art-app`, `com.samsung.tv.coba.art`, `com.samsung.tv.home.art`, `com.samsung.tv.ambient-support`.
- Input, remote, keyboard, settings and account: `com.samsung.tv.remoteapp*`, `com.samsung.tv.sboard-app`, `com.samsung.tv.coba.setting*`, `com.samsung.tizen.samsung-account`, `tv6pbVMQFF.PrivacyChoices`.
- Rooting, firmware changes, or writes to system partitions: out of scope.
