// SAMPLE channel list with made-up profiles (Asha, Ravi). Copy to channels.js (gitignored) and
// replace the people, shows, YouTube channels and lists with your own.
// Shows = what each profile is in the middle of; YouTube = top 5 of each Subscriptions tab;
// Lists = each app's watchlist / My List. Refresh by hand until there is a backend.
// Fields: who = profile to pick in the app (no app supports profile deep links);
// hint = what to do after picking the profile (default: "search for <title>").
// launch: {app, deep?: {PAYLOAD: '...'}}. Only YouTube video deep links work on this TV.
// feed: 'long' = uploads without Shorts (UULF playlist), 'all' = channel feed with Shorts filtered out.
(function () {
  var NFX = 'org.tizen.netflix-app', HOT = 'fiZNCxMH9Y.Hotstar', PRIME = 'org.tizen.primevideo',
      YT = '9Ur5IzDKqV.TizenYouTube';
  var RED = ['#7a1020', '#1a0508'], BLUE = ['#1b2a8a', '#070b24'], TEAL = ['#0b4f7a', '#04121c'],
      YTC = ['#8a1a1a', '#1f0606'], GOLD = ['#8a5a10', '#211504'], GREEN = ['#0f6a4a', '#031a12'],
      PURP = ['#5a1a7a', '#14061c'];

  function show(num, title, service, app, who, now, sub, progress, mins, color) {
    return { num: num, title: title, service: service, kind: 'show', who: who, now: now, sub: sub,
      progress: progress, mins: mins, color: color, launch: { app: app },
      desc: who + ' is in the middle of this on ' + service + '.' };
  }
  // cid = YouTube channel id. Videos come from the channel's public uploads feed (no API key).
  function yt(num, channel, who, cid, feed) {
    return { num: num, title: channel, service: 'YouTube', kind: 'yt', who: who, cid: cid, feed: feed || 'long',
      now: 'Latest uploads', sub: 'Subscribed', progress: 0, mins: 0, color: YTC, launch: { app: YT },
      desc: 'One of ' + who + "'s most-watched subscriptions.",
      hint: 'search for ' + channel + ' and open the channel' };
  }
  function list(num, service, app, who, items, where, color) {
    return { num: num, title: who + "'s " + where, service: service, kind: 'list', who: who,
      now: items[0], sub: items.length + ' saved', progress: 0, mins: 0, color: color, launch: { app: app },
      items: items, where: where, desc: items.join(' · '), hint: 'open ' + where };
  }

  // Apps everyone shares, so no profile to pick.
  function app(num, name, id, color, sub, feed) {
    return { num: num, title: name, service: name, kind: 'app', shared: true, feed: feed, now: sub, sub: 'Shared',
      progress: 0, mins: 0, color: color, launch: { app: id }, desc: 'One login for both of you, so no profile to pick.', hint: 'pick what to watch' };
  }

  // Every other app on the TV, for the "All apps" row (no profile hint, just opens the app).
  function tvapp(num, name, id, color, sub) {
    return { num: num, title: name, service: name, kind: 'app', plain: true, now: sub, sub: 'App',
      progress: 0, mins: 0, color: color, launch: { app: id }, desc: 'Opens ' + name + '.' };
  }

  window.CHANNELS = window.CHANNELS || [
    // 100s: Asha, continue watching
    show(101, 'The Twilight Zone', 'Netflix', NFX, 'Asha', 'S2 · E6', '18m left', 0.4, 18, RED),
    show(102, 'Sherlock', 'Netflix', NFX, 'Asha', 'S1 · E2', 'Next episode', 0, 0, RED),
    show(103, 'Planet Earth II', 'JioHotstar', HOT, 'Asha', 'S1 · E3', '31m left', 0.3, 31, BLUE),
    show(104, 'The Expanse', 'Prime Video', PRIME, 'Asha', 'S3 · E4', 'Next episode', 0, 0, TEAL),
    show(105, 'Charade', 'Prime Video', PRIME, 'Asha', 'Movie', '1h 2m left', 0.4, 62, TEAL),

    // 200s: Ravi, continue watching
    show(201, 'Bluey', 'JioHotstar', HOT, 'Ravi', 'S3 · E12', 'Next episode', 0, 0, BLUE),
    show(202, 'The Great British Bake Off', 'Netflix', NFX, 'Ravi', 'S9 · E4', '22m left', 0.5, 22, RED),
    show(203, 'His Girl Friday', 'Prime Video', PRIME, 'Ravi', 'Movie', '48m left', 0.5, 48, TEAL),
    show(204, 'Ted Lasso', 'JioHotstar', HOT, 'Ravi', 'S2 · E5', '12m left', 0.7, 12, BLUE),

    // 300s: Asha, YouTube
    yt(301, 'NASA', 'Asha', 'UCLA_DiR1FfKNvjuUpBHmylQ'),
    yt(302, 'Kurzgesagt', 'Asha', 'UCsXVk37bltHxD1rDPwtNM8Q'),

    // 400s: Ravi, YouTube
    yt(401, 'TED', 'Ravi', 'UCAuUUnT6oDeKwE6v1NGQxug'),
    yt(402, 'Tom Scott', 'Ravi', 'UCBa659QWEk1AI4Tg--mrJ2A'),

    // 500s: watchlists
    list(501, 'Netflix', NFX, 'Asha', ['Metropolis', 'Nosferatu', 'The General'], 'My List', RED),
    list(502, 'JioHotstar', HOT, 'Ravi', ['Night of the Living Dead', 'Casablanca', 'Rear Window'], 'Watchlist', BLUE),
    list(503, 'Prime Video', PRIME, 'Ravi', ['Vertigo', 'Plan 9 from Outer Space'], 'My Stuff', TEAL),

    // 600s: free live TV and music
    { num: 601, title: 'Samsung TV Plus', service: 'Samsung TV Plus', kind: 'live', now: 'LIVE · Free channels', sub: 'News, movies, kids',
      progress: 1, mins: 0, color: GOLD, launch: { app: 'com.samsung.tv.tvplus' }, desc: 'Free live channels from Samsung.' },
    { num: 602, title: 'Experience Plus', service: 'Experience Plus', kind: 'live', now: 'LIVE · Free TV', sub: 'Free live channels',
      progress: 1, mins: 0, color: PURP, launch: { app: 'MR1fLJV4w5.SmartTVShop' }, desc: 'Samsung Experience Plus free live TV.' },
    // 610s: shared-account apps (one login or no usable profiles), shown on the Together tab.
    // feed: 'dropout' / 'nebula' = the Guide reads that service's public new-releases list.
    tvapp(621, 'Netflix', NFX, RED, 'Shows and films'),
    tvapp(622, 'Prime Video', PRIME, TEAL, 'Shows and films'),
    tvapp(623, 'JioHotstar', HOT, BLUE, 'Shows, films, cricket'),
    tvapp(624, 'YouTube', YT, YTC, 'Videos'),
    tvapp(625, 'Stremio', 'IkWsFHtOY9.Stremio', PURP, 'Films and series'),
    tvapp(626, 'Emby', 'vYmY3ACVaa.emby', GREEN, 'Your media library'),
    tvapp(627, 'FanCode', '0KIXYIdUgJ.FanCode', GOLD, 'Live sport'),
    tvapp(628, 'JioCinema', 'KCKrPXpbAS.JioCinema', ['#8a1a5a', '#1f0614'], 'Films and shows'),
    tvapp(629, 'VZY', 'Svk3JmqSwF.vzyoneprod', ['#3a3a8a', '#0b0b1f'], 'Streaming'),
    app(611, 'Dropout', 'MjdLQbVh6K.Dropout', ['#c9b000', '#1c1800'], 'Comedy · shared account', 'dropout'),
    app(612, 'Nebula', 'PFpUF2pEzm.nebulasmarttv', ['#2b59c3', '#060d1f'], 'Creators · shared account', 'nebula'),
    app(613, 'Apple TV', 'com.samsung.tv.aria-video', ['#4a4a4f', '#0d0d0f'], 'Apple TV+'),
    app(614, 'Crunchyroll', 'OGLLvqej7u.CrunchyrollWebApp', ['#c45a10', '#1f0d02'], 'Anime'),
    app(615, 'ZEE5', 'wKDM33Rods.ZEE5', ['#6b1f8a', '#14061c'], 'Indian shows and films'),
    app(616, 'SonyLIV', 'EUKHUxrGQA.SonyLIV', ['#1f3f8a', '#060c1f'], 'Indian shows, sport'),

    { num: 603, title: 'Spotify', service: 'Spotify', kind: 'music', now: 'Music', sub: 'Pick up where you left off',
      progress: 0, mins: 0, color: GREEN, launch: { app: 'rJeHak5zRg.Spotify' }, desc: 'Opens Spotify.' },

    // 700s-900s: recommendations from scripts/recommend.py (recs.js); OK opens a picker
    { num: 701, title: 'For Asha', service: 'Picks', kind: 'recs', recs: 'Asha', who: 'Asha', now: 'Recommended', sub: 'Picks',
      progress: 0, mins: 0, color: PURP, launch: { app: NFX }, desc: 'Shows and movies picked for Asha.' },
    { num: 801, title: 'For Ravi', service: 'Picks', kind: 'recs', recs: 'Ravi', who: 'Ravi', now: 'Recommended', sub: 'Picks',
      progress: 0, mins: 0, color: PURP, launch: { app: NFX }, desc: 'Shows and movies picked for Ravi.' },
    { num: 901, title: 'Watch together', service: 'Picks', kind: 'recs', recs: 'together', now: 'Recommended', sub: 'Picks',
      progress: 0, mins: 0, color: PURP, launch: { app: NFX }, desc: 'Picks you would both enjoy.' }
  ];
})();
