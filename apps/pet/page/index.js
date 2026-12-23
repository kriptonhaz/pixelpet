(() => {
  const page = __$$hmAppManager$$__.currentApp.current;

  // @include ../inc/core.js
  // @include ../inc/wild.js
  // @include ../inc/eyes.js
  // @include ../inc/games.js
  // @include ../inc/link.js

  // Two save slots, written in turn, so an interrupted write cannot lose the pet.
  const SLOTS = ['pet0.json', 'pet1.json'];

  function readSlot(name) {
    let fd = -1;
    try {
      const res = hmFS.stat(name);
      if (res[1] !== 0 || !res[0] || res[0].size <= 0) return null;
      fd = hmFS.open(name, hmFS.O_RDONLY);
      if (fd < 0) return null;
      const bytes = new Uint8Array(res[0].size);
      hmFS.read(fd, bytes.buffer, 0, bytes.length);
      let text = '';
      for (let i = 0; i < bytes.length; i++) text += String.fromCharCode(bytes[i]);
      const s = Pet.upgrade(JSON.parse(text));
      return Pet.valid(s) ? s : null;
    } catch (e) {
      return null;
    } finally {
      if (fd >= 0) hmFS.close(fd);
    }
  }

  function load() {
    const a = readSlot(SLOTS[0]), b = readSlot(SLOTS[1]);
    return a && b ? (a.n > b.n ? a : b) : a || b;
  }

  function save(s) {
    let fd = -1;
    try {
      s.n++;
      const text = JSON.stringify(s), bytes = new Uint8Array(text.length);
      for (let i = 0; i < text.length; i++) bytes[i] = text.charCodeAt(i);
      fd = hmFS.open(SLOTS[s.n % 2], hmFS.O_RDWR | hmFS.O_CREAT | hmFS.O_TRUNC);
      if (fd >= 0) hmFS.write(fd, bytes.buffer, 0, bytes.length);
    } catch (e) {
    } finally {
      if (fd >= 0) hmFS.close(fd);
    }
  }

  // The system opens this page when a reminder is due. Only one is ever pending.
  const APP_ID = 7834418;
  let alarmFailed = false;

  function plan(s, minuteOfDay, floor) {
    const now = Date.now();
    if (s.alarm >= 0) { try { hmApp.alarmCancel(s.alarm); } catch (e) {} }
    s.alarm = -1;
    s.due = 0;
    alarmFailed = false;
    const wait = s.mute ? -1 : Pet.nextAlert(s, now, minuteOfDay);
    if (wait < 0) return;
    const delay = Math.ceil(Math.max(wait, floor || 0) / 1000) + 15;  // let an open app react first
    try {
      const id = hmApp.alarmNew({ file: 'page/index', url: 'page/index', appid: APP_ID, delay, param: 'alert' });
      if (typeof id === 'number' && id >= 0) { s.alarm = id; s.due = now + delay * 1000; } else alarmFailed = true;
    } catch (e) { alarmFailed = true; }
  }

  const VERSION = '2.7.0';
  const FRAME = 300, PW = 128, PH = 128, SKY = 66, FLOOR = 122, MID = 32;
  const GAME_FRAME = 40;
  const LIGHT = 24, STRONG = 28, ALARM = 5, TURN_SOON = 0, TURN_NOW = 9;                    // vibration scenes: 20 ms, 600 ms, until stopped, two short, four short
  const COLORS = [0xffffff, 0x7be08a, 0x7fb0ff, 0xffd640];      // by rarity
  const RARITY = ['common', 'uncommon', 'rare', 'LEGENDARY'];
  const HINTS = { sleep: 'Zzz...', hungry: 'I\'m hungry!', bored: 'Bored, let\'s walk!',
                  happy: 'So happy!', idle: 'Hello!', danger: 'Help me...',
                  weak: 'I feel weak...', peckish: 'Tummy rumbles...', restless: 'Hmm, what to do?' };
  const SKIES = ['', 'Sunny day ahead!', 'Hot day ahead...', 'Cloudy day ahead', 'Rain expected today', 'Storm expected!', 'Snow expected!', 'Foggy day ahead'];
  const LIVE = ['', 'Sunny outside!', 'So hot today...', 'Cloudy outside', 'It\'s raining!', 'Thunder outside!', 'It\'s snowing!', 'Foggy outside'];
  const LOOPS = [2, 2, 2, 2, 3, 4, 3, 2];                      // backdrop frames per weather
  const TRICKS = ['Blooming!', 'Peck peck peck!', 'Gulp! A fly!', 'Playing ball!', 'Wheee, sliding!',
                  'Blub blub...', 'Hyaaa!', 'GROAAAR!'];

  let s, frame = 0, act = null, note = null, loop = null, alertUntil = 0, minuteNow = null, clock, stepper, buzzer;
  let arena = null, arenaUi = null, learnOff = false;
  let menu = null, sheet = 0, menuUntil = 0, confirm = null;
  let music = null, navOff = false;
  let bye = null, phoneAt = 0, told = '', toldAt = 0, post = [], posted = 0;
  let sky = null, city = '', days = [], sunset = '', now = '', game = null, nav = null, navUi = null, gameUi = null, onPress = null, stale = 0, shade = 0, checkUi = null, leaving = null;

  page.module = DeviceRuntimeCore.Page({
    build() {
      try { hmUI.setLayerScrolling(false); } catch (e) {}
      try { hmSetting.setBrightScreen(60); } catch (e) {}
      clock = hmSensor.createSensor(hmSensor.id.TIME);
      try { stepper = hmSensor.createSensor(hmSensor.id.STEP); } catch (e) {}
      try { buzzer = hmSensor.createSensor(hmSensor.id.VIBRATE); } catch (e) {}
      try { sky = hmSensor.createSensor(hmSensor.id.WEATHER); } catch (e) {}
      try { hmApp.registerGestureEvent(() => !!(game || nav || arena)); } catch (e) {}   // no accidental exit while playing

      const steps = () => (stepper && Number(stepper.current)) || 0;
      const minute = () => clock.hour * 60 + clock.minute;
      const buzz = (scene) => { try { buzzer.stop(); buzzer.scene = scene === undefined ? LIGHT : scene; buzzer.start(); } catch (e) {} };
      const persist = (floor) => { plan(s, minute(), floor); save(s); };
      minuteNow = minute;

      const text = (y, h, size, color, x, w, align) => hmUI.createWidget(hmUI.widget.TEXT, {
        x: x || 0, y, w: w || 192, h, text: '', text_size: size, color,
        align_h: align || hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V });

      // Only touch a widget when something changed: redraws are costly here.
      const put = (w, p) => {
        const key = JSON.stringify(p);
        if (w.key !== key) { w.key = key; w.ui.setProperty(hmUI.prop.MORE, p); }
      };
      const show = (w, on) => {
        if (w.on === on) return;
        w.on = on;
        w.ui.setProperty(hmUI.prop.VISIBLE, on);
        if (!on) stale = 2;
      };
      // Hiding a widget does not repaint what was under it. Changing the colour of
      // the full-screen base does, for everything on top of it as well.
      const refresh = () => {
        if (!stale) return;
        stale--;
        shade = 1 - shade;
        base.setProperty(hmUI.prop.MORE, { x: 0, y: 0, w: 192, h: 490, radius: 0, color: shade ? 0x010101 : 0x000000 });
      };
      const wrap = (ui) => ({ ui, key: '', on: true });
      const img = (x, y, w, h, src) => hmUI.createWidget(hmUI.widget.IMG, { x, y, w, h, src });
      const onTap = (w, fn) => w.ui.addEventListener(hmUI.event.CLICK_UP, () => {
        if (alertUntil) { alertUntil = 0; try { buzzer.stop(); } catch (e) {} }
        menuUntil = frame + 50;
        fn();
        draw();
      });

      const base = hmUI.createWidget(hmUI.widget.FILL_RECT, { x: 0, y: 0, w: 192, h: 490, radius: 0, color: 0x000000 });
      const title = wrap(text(14, 30, 24, 0xffffff));
      const info = wrap(text(43, 20, 15, 0x9a9ab0));
      const bg = wrap(img(0, SKY, 192, 192, 'w1d0.png'));
      // The sky right now, picked by the band itself: apps
      // cannot read the current conditions as a number, only the forecast. Two pictures
      // take turns, so it still moves. bg shows the forecast if this is not possible.
      const skyDark = Pet.isDark(minute()), nowSky = [];
      try {
        [0, 1].forEach((f) => nowSky.push(wrap(hmUI.createWidget(hmUI.widget.IMG_LEVEL, { x: 0, y: SKY, w: 192, h: 192, image_length: 29,
          image_array: Pet.FORECAST.map((k) => 'w' + (k || 3) + (skyDark ? 'n' : 'd') + (k === 5 && f ? 2 : f) + '.png'), type: hmUI.data_type.WEATHER_CURRENT }))));
      } catch (e) {}
      nowSky.forEach((w) => show(w, false));
      const pet = wrap(img(MID, FLOOR, PW, PH, 'egg0_0.png'));
      const eyes = wrap(img(192, 490, 36, 14, 'e0h.png'));      // other eyes laid over the pet
      show(eyes, false);
      const prop = wrap(img(0, 84, 50, 50, 'heart.png'));
      show(prop, false);
      const msg = wrap(text(258, 32, 18, 0xffe08a));
      const slots = [0, 1, 2, 3, 4, 5].map((i) => {
        const x = 8 + i % 3 * 60, y = i < 3 ? 292 : 370;
        return { x, y, icon: wrap(img(x, y, 56, 56, 'b_walk.png')), label: wrap(text(y + 56, 18, 14, 0xc8c8d4, x - 4, 64)) };
      });

      const say = (t, frames) => { note = { t, until: frame + (frames || 8) }; };
      const play = (name, frames, item) => { act = { name, item, from: frame, until: frame + frames }; };
      // Needs several taps within 3 seconds, so a stray touch does nothing.
      const sure = (what, taps, ask) => {
        if (!confirm || confirm.what !== what || frame > confirm.until) confirm = { what, left: taps };
        confirm.until = frame + 10;
        if (--confirm.left <= 0) { confirm = null; return true; }
        say(ask + ' (' + confirm.left + 'x)', 10);
        return false;
      };
      const newEgg = (pick, gift) => {
        s = Pet.reborn(s, Date.now(), pick || 0, gift || 0);
        act = null; menu = null;
        say('A new egg!');
        persist();
      };
      const nope = (t) => { say(t); buzz(STRONG); };
      const BLOCKED = { dead: 'Your pet is gone', egg: 'Still an egg, tap it', sick: 'Needs medicine first', weak: 'Too hungry...' };

      // Caring for a sleeping pet wakes it.
      const rouse = () => Pet.wake(s, minute(), Date.now());
      const feed = (i) => {
        const r = Pet.feed(s, i), f = Pet.FOODS[i];
        if (BLOCKED[r]) return nope(BLOCKED[r]);
        if (r === 'full') return nope('I\'m full');
        if (r === 'love') Wild.note(s, 'love', 1);
        play(r === 'no' ? 'refuse' : r === 'love' ? 'yum' : 'eat', 8, f.id);
        if (rouse()) say('Yawn... who\'s there?'); else say({ no: 'No ' + f.name.toLowerCase() + '!', love: 'Yum, love it!', ok: 'Nom nom!', meh: 'Hmm, not my favorite' }[r]);
        buzz(r === 'no' ? STRONG : LIGHT);
        persist();
      };
      const cure = (i) => {
        const r = Pet.cure(s, i);
        if (BLOCKED[r]) return nope(BLOCKED[r]);
        if (r === 'healthy') return nope('I\'m healthy');
        play(r === 'wrong' ? 'refuse' : 'cure', 8, Pet.MEDS[i].id);
        say({ wrong: 'That didn\'t help...', more: 'One more time', ok: 'All better!' }[r]);
        if (r === 'ok') menu = null;
        buzz(r === 'wrong' ? STRONG : LIGHT);
        persist();
      };
      const walk = () => {
        const woke = rouse(), r = Pet.toggleWalk(s, steps());
        if (BLOCKED[r]) return nope(BLOCKED[r]);
        say(woke ? 'Yawn... a walk now?' : r === 'ok' ? 'Let\'s walk!' : 'Walk ended');
        if (r === 'ok') buzz();
        persist();
      };
      const open = (name) => {
        if (s.died) return nope(BLOCKED.dead);
        if (s.stage === 0) return nope(BLOCKED.egg);
        menu = name;
        sheet = 0;
      };
      const readSky = () => {
        let k = 0;
        days = []; sunset = ''; now = '';
        try {
          const all = sky.getForecastWeather(), f = all.forecastData, d = f.count > 0 && f.data[0];
          city = String(all.cityName || '');
          if (city) s.city = Wild.hashText(city);            // the town decides which monsters live there
          if (d && typeof d.index === 'number') {
            k = Pet.weather(d.index, d.high);
            for (let i = 0; i < f.count && f.data[i] && typeof f.data[i].index === 'number'; i++) days.push(f.data[i]);
            if (k && typeof sky.current === 'number') now = sky.current + '°';
          }
          const sun = all.tideData && all.tideData.count > 0 && all.tideData.data[0].sunset;
          if (sun && typeof sun.hour === 'number') sunset = sun.hour + ':' + (sun.minute < 10 ? '0' : '') + sun.minute;
        } catch (e) {}
        const p = Pet.skyNow(s, Date.now());                 // the phone app knows better, if it is there
        if (p) {
          k = p.k; now = p.t + '°'; sunset = p.s || sunset;
          if (!city && p.c) s.city = Wild.hashText(p.c);
          city = p.c || city;
          if (p.d.length) days = p.d.map((d) => ({ k: d[0], high: d[1], low: d[2] }));
        }
        const changed = k !== s.wx;
        s.wx = k;
        return changed;
      };
      const remind = () => {
        s.mute = s.mute ? 0 : 1;
        persist();
        say(s.mute ? 'Alerts off' : alarmFailed ? 'Alerts failed' : 'Alerts on');
      };
      const release = () => {
        if (sure('release', 3, s.died ? 'New egg?' : 'Release ' + (s.stage ? s.name : 'egg') + '?')) openHatch();
      };
      const rename = () => {
        if (s.stage === 0 || s.died) return nope(s.died ? BLOCKED.dead : BLOCKED.egg);
        if (sure('name', 2, 'New name?')) { Pet.rename(s); say('I\'m ' + s.name + '!'); persist(); }
      };
      const choose = () => {
        const r = Pet.canPlay(s);
        if (r !== 'ok') return nope(BLOCKED[r]);
        menu = 'game';
      };
      const CLOSE = { id: 'close', name: 'Close', fn: () => { menu = null; } };
      const PER = 4, pages = Math.ceil(Pet.FOODS.length / PER);
      const pick = (list, fn) => list.map((it, i) => ({ id: it.id, name: it.name, fn: () => fn(i) }));
      const FOOD = pick(Pet.FOODS, feed), MEDS = pick(Pet.MEDS, cure).concat([null, null, CLOSE]);
      const ALBUM = { id: 'book', name: 'Album', fn: () => openAlbum() };
      const GAMES = pick(Games.LIST, (i) => startGame(i)).concat([null, null, CLOSE]);
      const MAKAN = { id: 'nasi', name: 'Food', fn: () => open('food') }, OBAT = { id: 'suntik', name: 'Meds', fn: () => open('meds') },
        JALAN = { id: 'walk', name: 'Walk', fn: walk }, MAIN = { id: 'play', name: 'Play', fn: choose },
        ATUR = { id: 'more', name: 'More', fn: () => { menu = 'set'; sheet = 0; } },
        MORE = { id: 'next', name: '', fn: () => { sheet = (sheet + 1) % (menu === 'set' ? 3 : pages); } };
      const items = () => {
        if (menu === 'food') {
          const page = FOOD.slice(sheet * PER, sheet * PER + PER);
          MORE.name = 'Next ' + (sheet + 1) + '/' + pages;
          return page.concat([MORE, CLOSE]);
        }
        if (menu === 'meds') return MEDS;
        if (menu === 'game') return GAMES;
        if (menu === 'set') {
          MORE.name = 'Next ' + (sheet + 1) + '/3';
          const egg = { id: 'door', name: s.died ? 'New egg' : 'Release', fn: release }, eggs = { id: 'eggs', name: 'Eggs', fn: openEggs };
          return [[{ id: 'stat', name: 'Status', fn: openStatus }, { id: 'task', name: 'Quests', fn: openQuests }, s.died ? egg : eggs, { id: 'compass', name: 'Navigate', fn: () => openNav() }],
            [{ id: 'hall', name: 'Hall', fn: openHall }, { id: 'tag', name: 'Name', fn: rename }, ALBUM, { id: 'info', name: 'About', fn: openAbout }],
            [s.died ? eggs : egg, { id: s.mute ? 'bell0' : 'bell1', name: s.mute ? 'Alert: off' : 'Alert: on', fn: remind }, { id: 'w0', name: 'Check', fn: openCheck }, null]][sheet].concat([MORE, CLOSE]);
        }
        return [MAKAN, OBAT, JALAN, MAIN, { id: 'w' + s.wx, name: 'Forecast', fn: openWeather }, ATUR];
      };

      slots.forEach((slot, i) => onTap(slot.icon, () => { const it = items()[i]; if (it) it.fn(); }));

      // Raw values on screen, to find out what this firmware lets an app read.
      const probe = (f) => { try { return String(f()); } catch (e) { return 'ERR ' + e; } };
      let heard = '';
      const greet = () => Link.start(APP_ID, (text) => { heard = text; Link.send(APP_ID, 4, 'PP1|OK ' + text + '~'); });
      const report = () => {
        const l = Link.state();
        return ['v' + VERSION + '  ' + (city || 'no city'), 'BLE ' + probe(() => typeof hmBle) + ' open=' + l.open, 'status=' + probe(() => hmBle.connectStatus()),
          'in=' + l.count, l.last, 'nav ' + s.crash + ' off ' + (s.off || 0) + 's  week ' + s.trek + '  text=' + heard.slice(0, 40), l.error.slice(0, 70)];
      };
      const CHECK_Y = [[40, 20], [64, 38], [106, 20], [130, 20], [154, 76], [234, 58], [296, 76]];
      // Deleted widgets can stay on the real screen, so overlays are made once and
      // then parked: emptied, moved to a corner and hidden.
      const CORNER = { x: 191, y: 489, w: 1, h: 1 };
      function park(w, kind) {
        if (kind === 'text') put(w, { text: '' });
        else if (kind === 'rect') put(w, { x: CORNER.x, y: CORNER.y, w: 1, h: 1, radius: 0, color: 0 });
        else put(w, { x: 192, y: 490, w: 50, h: 50, src: 'heart.png' });
        show(w, false);
      }
      // What the phone plays: M|1|title|artist, or M|0. The phone answers our hello.
      const SONG_OLD = 32000;
      function askSong() {
        Link.start(APP_ID, hearSong);
        Link.send(APP_ID, 4, 'PP1|H~');
      }
      // The phone app shows this pet and its album, but only shows them: everything it
      // knows is sent from here, and nothing it sends can change the pet.
      // P|version|where|stage|species|form|name|level|xp|xp needed|hp|wins|mood|act|item|walked|goal|
      //   ill|night pet|born|weather|died|by whom|seconds to hatch|steps today
      const sec = (t) => Math.floor(t / 1000);
      function petLine(where) {
        const m = Pet.mood(s, minute(), Date.now()), w = s.walk || { done: 0, goal: 0 };
        return ['P', VERSION, where, s.stage, s.sp, s.form, s.name, s.lv, s.xp, s.lv >= 50 ? 0 : Pet.xpFor(s.lv), s.died ? 0 : Math.max(1, Math.round(100 - s.hurt)), s.wins,
          m === 'idle' && Pet.hunch(s) || m, act ? act.name : '', act && act.item || '', w.done, w.goal, s.ill, s.night, sec(s.born), s.wx, sec(s.died), s.slain,
          s.stage ? 0 : Math.max(0, sec(Pet.HATCH_MS - s.warm)), steps()].join('|');
      }
      const listening = () => Date.now() - phoneAt < 60000;
      function tellPet(where, always) {
        if (!listening()) return;
        const line = petLine(where), key = line.split('|').filter((x, i) => [8, 15, 23, 24].indexOf(i) < 0).join('|');   // counters alone can wait
        if (key === told && !always) return;
        told = key; toldAt = frame;
        Link.send(APP_ID, 4, 'PP1|' + line + '~');
      }
      // B|monsters|pet forms as in the save, then L|number|of|name|form|level|hours|wins|end per past pet.
      function postBook() {
        posted = frame;
        post = ['B|' + s.dw + '|' + s.df].concat(s.hall.length ? s.hall.map((h, i) => ['L', i, s.hall.length, h.n, h.f, h.l, h.h, h.w, h.by].join('|')) : ['L|0|0']);
      }
      let bookKey = '';
      function keepPhone() {
        if (!listening()) return;
        const key = s.dw + s.df + s.hall.length + s.born;
        if (key !== bookKey || frame - posted > 400) { bookKey = key; postBook(); }
        if (frame - toldAt >= 4) tellPet('home', frame % 30 === 0);
        if (post.length && frame % 2) Link.send(APP_ID, 4, 'PP1|' + post.shift() + '~');
      }
      function hearPhone(f) {
        if (f[0] !== 'W') return false;
        if (!listening()) { told = ''; bookKey = ''; }      // it has just come: tell it everything
        phoneAt = Date.now();
        const was = s.sky, p = Pet.skyFrom(f, phoneAt), same = (a, b) => JSON.stringify([a.k, a.t, a.h, a.c, a.s, a.d]) === JSON.stringify([b.k, b.t, b.h, b.c, b.s, b.d]);
        if (!was && !p) return true;
        if (was && p && same(was, p) && Math.abs(was.at - p.at) < 600000) return true;
        s.sky = p;
        readSky();
        persist(nav ? 600000 : 0);
        return true;
      }
      function hearSong(line) {
        const f = line.split('|');
        if (hearPhone(f)) return;
        if (f[0] === 'N' && !navOff && !nav && !game && !arena && !(checkUi && checkUi.open)) { openNav(); return hearNav(line); }   // Maps is running
        if (f[0] !== 'M') return;
        if (f[1] !== '1' || f.length < 4) { music = null; return; }
        const key = f[2] + '|' + f[3];
        if (!music || music.key !== key) music = { key, from: frame, pages: pagesOf(f[2]).concat(pagesOf(f[3])) };
        music.at = Date.now();
      }
      // Cuts a long title into pieces that fit the line under the pet.
      function pagesOf(t) {
        const out = [], wide = (x) => { let n = 0; for (let i = 0; i < x.length; i++) n += x.charCodeAt(i) > 0x2E7F ? 2 : 1; return n; };
        let row = '';
        t.split(' ').forEach((word) => {
          if (row && wide(row + ' ' + word) > 18) { out.push(row); row = ''; }
          row = row ? row + ' ' + word : word;
          while (wide(row) > 18) { let n = row.length; while (wide(row.slice(0, n)) > 18) n--; out.push(row.slice(0, n)); row = row.slice(n); }
        });
        return row ? out.concat([row]) : out;
      }
      function openCheck() {
        menu = null;
        greet();
        if (checkUi) { checkUi.open = true; checkUi.done = false; showCheck(); return; }
        const back = hmUI.createWidget(hmUI.widget.FILL_RECT, { x: 0, y: 0, w: 192, h: 490, radius: 0, color: 0x000000 });
        const lines = CHECK_Y.map((c) => hmUI.createWidget(hmUI.widget.TEXT, { x: 10, y: c[0], w: 172, h: c[1], text: '', text_size: 14,
          color: 0xffffff, align_h: hmUI.align.LEFT, align_v: hmUI.align.TOP, text_style: hmUI.text_style.WRAP }));
        checkUi = { back: wrap(back), lines: lines.map(wrap), open: true, done: false };
        [back].concat(lines).forEach((w) => w.addEventListener(hmUI.event.CLICK_UP, () => { checkUi.done = true; }));
        showCheck();
      }
      function showCheck() {
        const r = report();
        put(checkUi.back, { x: 0, y: 0, w: 192, h: 490, radius: 0, color: 0x000000 });
        show(checkUi.back, true);
        checkUi.lines.forEach((w, i) => { show(w, true); put(w, { text: r[i] }); });
      }
      function closeCheck() {
        checkUi.open = false;
        askSong();
        checkUi.lines.forEach((w) => park(w, 'text'));
        park(checkUi.back, 'rect');
      }

      // Directions sent by PixelPet Nav on the phone, straight to this screen:
      // N|arrow|metres|turn|road while navigating, I when Maps has stopped.
      const TURN = { 'Belok kiri': 'Turn left', 'Belok kanan': 'Turn right', 'Agak ke kiri': 'Slight left', 'Agak ke kanan': 'Slight right',
        'Belok tajam kiri': 'Sharp left', 'Belok tajam kanan': 'Sharp right', 'Ambil kiri': 'Keep left', 'Ambil kanan': 'Keep right',
        'Putar balik': 'U-turn', 'Putar balik kiri': 'U-turn', 'Putar balik kanan': 'U-turn', 'Lurus': 'Go straight', 'Mulai jalan': 'Start',
        'Gabung jalur': 'Merge', 'Bundaran': 'Roundabout', 'Keluar bundaran': 'Leave roundabout', 'Sampai tujuan': 'Arrived',
        'Tujuan di kiri': 'On your left', 'Tujuan di kanan': 'On your right', 'Ikuti Maps': 'Follow Maps' };   // the phone app sends Indonesian
      const SILENT = 25000, RESUME = 1800000, GIVE_UP = 300000;
      // Asking again while a request runs did not extend it on the band, so cancel
      // first. A 36000 s request together with hmApp.setScreenKeep(true) restarted the band
      // in 2.0; 600 s after a cancel does not.
      function stayLit() {
        try { hmSetting.setBrightScreenCancel(); } catch (e) {}
        try { hmSetting.setBrightScreen(600); } catch (e) {}
      }
      // Brings this screen back after the display went off. Tried by itself, some seconds
      // after everything else; if the band restarts on it (mark 4) it is never used again.
      let keeping = false;
      function comeBack(on) {
        if (s.crash === 4 || keeping === on) return;
        keeping = on;
        try { hmApp.setScreenKeep(on); } catch (e) {}
      }
      // Leaves a mark in the save before each part of opening this screen. If the
      // band restarts, the next start finds it and does not come back here by itself.
      const risky = (n) => { s.risk = n; save(s); };
      function openNav(wait) {
        menu = null; act = null; note = null; alertUntil = 0;
        s.nav = 0;
        risky(1);
        if (!navUi) {
          const u = navUi = {};
          u.back = wrap(hmUI.createWidget(hmUI.widget.FILL_RECT, { x: 0, y: 0, w: 192, h: 490, radius: 0, color: 0x000000 }));
          u.far = wrap(text(34, 50, 40, 0xffffff));
          u.arrow = wrap(img(32, 88, 128, 128, 'a_wait.png'));
          u.turn = wrap(text(222, 30, 22, 0xffe08a));
          u.road = wrap(hmUI.createWidget(hmUI.widget.TEXT, { x: 8, y: 254, w: 176, h: 54, text: '', text_size: 19, color: 0xffffff,
            align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V, text_style: hmUI.text_style.WRAP }));
          u.hero = wrap(img(63, 330, Games.PET_W, Games.PET_H, 'heart.png'));
          u.quit = wrap(text(410, 44, 18, 0xc8c8d4, 41, 110));
          u.quit.ui.addEventListener(hmUI.event.CLICK_UP, () => { if (nav) nav.leave = true; });
        }
        nav = { at: 0, step: null, key: '', far: -1, leave: false, from: frame, since: Date.now(), tick: Date.now(), end: Date.now() + (wait || GIVE_UP) };
        [navUi.back, navUi.far, navUi.arrow, navUi.turn, navUi.road, navUi.quit].forEach((w) => show(w, true));
        put(navUi.back, { x: 0, y: 0, w: 192, h: 490, radius: 0, color: 0x000000 });
        put(navUi.quit, { text: 'Exit' });
        paintNav();
        risky(2);
        if (s.crash !== 2) stayLit();
        if (s.kept) comeBack(true);
        risky(3);
        Link.start(APP_ID, hearNav);
        Link.send(APP_ID, 4, 'PP1|V~');
        s.nav = Date.now();
        tellPet('nav');
        persist(600000);                                    // no reminder on the road
      }

      function hearNav(line) {
        if (!nav) return;
        const f = line.split('|');
        if (hearPhone(f)) return;
        nav.at = Date.now();
        if (f[0] !== 'N' || f.length < 5) { nav.step = null; nav.key = ''; nav.far = -1; return; }
        nav.end = nav.at + GIVE_UP;
        const far = parseInt(f[2], 10), key = f[1] + f[3] + f[4], was = nav.far;
        // A new instruction, or the same one again after passing the last.
        const fresh = key !== nav.key || (was >= 0 && was < 100 && far > was + 150);
        nav.step = { arrow: f[1], far, turn: TURN[f[3]] || f[3], road: f[4] };
        nav.key = key;
        if (f[4]) s.spot = Wild.hashText(f[4]);             // monsters differ from road to road
        nav.far = far;
        if (fresh) buzz(STRONG);
        else if (was > 80 && far >= 0 && far <= 80) buzz(TURN_NOW);
        else if (was > 300 && far >= 0 && far <= 300) buzz(TURN_SOON);
      }

      function paintNav() {
        const u = navUi, n = nav.step, quiet = Date.now() - nav.at > SILENT, odd = (frame >> 1) % 2;
        const far = !n || n.far <= 0 ? '' : n.far >= 1000 ? (n.far / 1000).toFixed(1).replace('.', ',') + ' km' : n.far + ' m';
        put(u.far, { text: n && !quiet ? far : '' });
        put(u.arrow, { x: 32, y: 88, w: 128, h: 128, src: 'a_' + (n && !quiet ? n.arrow : 'wait') + '.png' });
        put(u.turn, { text: n && !quiet ? n.turn : nav.at && quiet ? 'Phone lost?' : 'Waiting for Maps' });
        put(u.road, { text: n && !quiet ? n.road : 'Start navigation on your phone' });
        const alive = s.stage > 0 && !s.died, c = frame % 12;
        show(u.hero, alive);
        if (alive) put(u.hero, { x: 63 + (n ? ((c < 6 ? c : 12 - c) - 3) * 6 : 0), y: 330 - (n ? odd * 4 : 0), w: Games.PET_W, h: Games.PET_H,
                                 src: 'g' + Pet.formId(s.sp, s.form) + '.png' });
      }

      function navStep() {
        if (nav.leave) navOff = true;                       // stay out until the app is opened again
        if (nav.leave || Date.now() > nav.end) return closeNav();
        const age = frame - nav.from;
        if (age % 10 === 0) { Link.start(APP_ID, hearNav); Link.send(APP_ID, 4, 'PP1|V~'); }   // tells the phone this screen is open
        if (age === 20) {                                   // six seconds without trouble
          risky(s.kept || s.crash === 4 ? 0 : 4);
          if (!s.kept) comeBack(true);
        }
        if (age === 40 && s.risk === 4) { s.kept = 1; risky(0); }
        if (s.crash !== 2 && (Date.now() - nav.tick > 2500 || age % 67 === 66)) stayLit();   // every 20 s, and after a pause: the screen has been off
        nav.tick = Date.now();
        if (age % 1000 === 999) { s.nav = nav.tick; persist(600000); }
        paintNav();
      }

      function closeNav() {
        nav = null;
        s.nav = 0;
        s.risk = 0;
        comeBack(false);
        try { hmSetting.setBrightScreenCancel(); } catch (e) {}
        try { hmSetting.setBrightScreen(60); } catch (e) {}
        askSong();
        const u = navUi;
        [u.far, u.turn, u.road, u.quit].forEach((w) => park(w, 'text'));
        [u.arrow, u.hero].forEach((w) => park(w, 'img'));
        park(u.back, 'rect');
        persist();
      }

      function makeGameUi() {
        const box = () => wrap(hmUI.createWidget(hmUI.widget.FILL_RECT, { x: 191, y: 489, w: 1, h: 1, radius: 0, color: 0 }));
        const pic = (w, h) => wrap(img(192, 490, w, h, 'heart.png')), u = {};
        u.sky = box();
        u.parts = [box(), box(), box(), box()];
        u.floor = box();
        u.dirt = [box(), box(), box()];
        u.props = [pic(50, 50), pic(50, 50), pic(50, 50)];
        u.hero = pic(Games.PET_W, Games.PET_H);
        u.top = wrap(text(18, 34, 28, 0xffffff));
        u.line = wrap(text(132, 28, 18, 0xffffff));
        u.sub = wrap(text(162, 24, 15, 0xffe08a));
        u.quit = wrap(text(440, 36, 16, 0xffffff, 46, 100));
        u.parts.concat(u.props).forEach((w) => show(w, false));
        [u.sky, u.floor, u.hero, u.top, u.line, u.sub].concat(u.parts, u.dirt, u.props)
          .forEach((w) => w.ui.addEventListener(hmUI.event.CLICK_DOWN, () => { if (game) onPress(); }));
        u.quit.ui.addEventListener(hmUI.event.CLICK_UP, () => { if (game) leaving = leaving || {}; });
        return u;
      }

      // Mini games run on their own widgets above the page, with a faster timer.
      function startGame(kind) {
        rouse();
        const best = s.hi[kind], small = 'g' + Pet.formId(s.sp, s.form) + '.png';
        const G = Games;
        const night = Pet.isDark(minute()), floor = [G.GROUND, G.TRACK, G.BELT][kind];
        menu = null; act = null; note = null;
        tellPet('game');
        persist(600000);                                 // no reminder in the middle of a game
        game = G.create(kind, s.stage, Math.random);
        if (loop !== null) timer.stopTimer(loop);
        if (!gameUi) gameUi = makeGameUi();
        const { parts, dirt, props, hero, top, line, sub, quit } = gameUi, block = (w, y, h, color) => put(w, { x: 0, y, w: 192, h, radius: 0, color });
        block(gameUi.sky, 0, 490, night ? 0x181a42 : 0x5aa9d6);
        block(gameUi.floor, floor, 490 - floor, 0x3c8a4c);
        [gameUi.sky, gameUi.floor, hero, top, line, sub, quit].concat(dirt).forEach((w) => show(w, true));
        dirt.forEach((d, i) => put(d, { x: i * 64, y: floor + 12, w: 24, h: 5, radius: 0, color: 0x2c6a3c }));
        put(quit, { text: 'Exit' });
        put(line, { text: G.LIST[kind].help });
        put(sub, { text: 'Best ' + best });
        let last = Date.now(), ended = 0, n = 0, lit = last, moved = 0;

        const finish = () => {
          ended = Date.now();
          const record = Pet.played(s, kind, game.score);
          Wild.note(s, 'score', game.score);
          persist(60000);
          buzz(STRONG);
          put(line, { text: record ? 'NEW RECORD!' : 'Game over!' });
          put(sub, { text: 'Score ' + game.score + '  Best ' + s.hi[kind] });
          show(line, true); show(sub, true);
        };
        const paint = () => {
          const g = game;
          put(hero, { x: Math.round(g.x), y: Math.round(g.y) - (kind && g.on && !g.over && n % 6 < 3 && g.v === 0 ? 3 : 0), w: G.PET_W, h: G.PET_H, src: small });
          put(top, { text: kind === 2 ? g.score + '   Lives ' + g.lives : '' + g.score });
          if (kind === 0) {
            g.things.forEach((p, i) => {
              const x = Math.max(0, Math.round(p.x)), w = Math.min(192, Math.round(p.x) + p.w) - x, low = p.mid + G.GAP / 2;
              [[G.TOP - 60, p.mid - G.GAP / 2], [low, G.GROUND]].forEach((q, j) => {
                const part = parts[i * 2 + j];
                show(part, w > 0);
                if (w > 0) put(part, { x, y: Math.round(q[0]), w, h: Math.round(q[1] - q[0]), radius: 0, color: 0x4cbb5c });
              });
            });
          } else {
            props.forEach((w, i) => {
              const c = g.things[i];
              show(w, !!c);
              if (c) put(w, { x: Math.round(c.x), y: Math.round(c.y), w: c.w, h: c.h,
                              src: kind === 1 ? 'cactus' + c.size + '.png' : c.bad ? 'bomb.png' : Pet.FOODS[c.food].id + '.png' });
            });
          }
          if (kind < 2 && g.on && !g.over) dirt.forEach((d, i) => put(d, { x: Math.round((i * 64 + 6400000 - moved) % 168), y: floor + 12, w: 24, h: 5, radius: 0, color: 0x2c6a3c }));
        };
        const tick = () => {
          if (leaving) return endGame(leaving.why);
          const now = Date.now(), dt = Math.max(0, now - last) / 1000;
          last = now;
          n++;
          if (now - lit > 20000) { lit = now; try { hmSetting.setBrightScreen(60); } catch (e) {} }
          if (ended) return refresh();
          G.step(game, dt);
          if (game.on) moved = (moved + dt * 100) % 168;
          paint();
          refresh();
          if (game.over) finish();
        };
        const restart = () => {
          game = G.create(kind, s.stage, Math.random);
          ended = 0; last = Date.now();
          show(line, false); show(sub, false);
          G.tap(game);
          paint();
        };
        onPress = () => {
          if (!game || leaving) return;
          if (ended) {
            if (Date.now() - ended < 700) return;           // still tapping from the game
            const r = Pet.canPlay(s);
            if (r === 'ok') { restart(); persist(600000); } else leaving = { why: BLOCKED[r] };
            return;
          }
          if (!game.on) { show(line, false); show(sub, false); }
          G.tap(game);
        };
        paint();
        loop = timer.createTimer(GAME_FRAME, GAME_FRAME, tick);
      }

      function endGame(why) {
        if (!game) return;
        if (loop !== null) timer.stopTimer(loop);
        loop = null;
        game = null;
        leaving = null;
        const u = gameUi;
        [u.quit, u.sub, u.line, u.top].forEach((w) => park(w, 'text'));
        [u.hero].concat(u.props).forEach((w) => park(w, 'img'));
        u.dirt.concat(u.parts, [u.floor, u.sky]).forEach((w) => park(w, 'rect'));
        if (why) nope(why); else say('Fun! Play again?');
        persist();
        resume();
      }
      // The first step may already open the evolution scene, which has its own timer.
      function resume() {
        step();
        if (!arena) loop = timer.createTimer(FRAME, FRAME, step);
      }

      // @include ../inc/arena.js

      onTap(title, () => { if (s.stage && !s.died) rename(); });
      onTap(pet, () => {
        if (s.died) return;
        if (s.stage === 0) { Pet.warm(s); play('wobble', 3); }
        else if (!act && !s.sick && !s.walk) play(frame % 2 ? 'love' : 'trick', 12);
      });

      function draw() {
        const kind = Pet.SPECIES[s.sp], night = Pet.isDark(minute()), mood = Pet.mood(s, minute(), Date.now());
        const odd = frame % 2, t = act ? frame - act.from : 0, name = act && act.name;
        let pose = 'idle', x = MID, y = FLOOR, p = null, src = null;
        let hint = Pet.needs(s)[0] === 'danger' ? HINTS.danger : mood === 'sick' ? Pet.ILLS[s.ill] : HINTS[mood];
        if (mood === 'idle' && Pet.hunch(s)) hint = HINTS[Pet.hunch(s)];
        else if ((mood === 'idle' || mood === 'happy') && s.boss === 1 && frame % 40 >= 26) hint = 'Something big is out there';
        else if ((mood === 'idle' || mood === 'happy') && s.wx && frame % 40 < 14) hint = Pet.enjoys(s) ? Pet.WEATHER[s.wx].name + ' today, yay!' : (Pet.skyNow(s, Date.now()) ? LIVE : SKIES)[s.wx];
        const need = mood === 'sick' || mood === 'hungry' || mood === 'walk';
        const song = music && !s.died ? music.pages[((frame - music.from) >> 3) % music.pages.length] : '';
        if (song && (!need || frame % 28 < 14)) hint = song;

        if (s.died) {
          src = 'grave.png';
          hint = s.slain ? 'Fell to ' + s.slain : 'Goodbye, ' + s.name;
        } else if (name === 'hatch') {
          x += odd ? 4 : -4;
          p = ['heart.png', 112 - t * 2];
          hint = kind.name + ' ' + RARITY[kind.rar] + '!';
        } else if (s.stage === 0) {
          const wait = Math.max(0, Pet.HATCH_MS - s.warm);
          if (act || music || frame % 8 < 2) x += odd ? 6 : -6;
          src = 'egg' + kind.rar + (s.warm > Pet.HATCH_MS * 0.6 ? '_1.png' : '_0.png');
          if (!song || frame % 28 < 14) hint = 'Hatching ' + Math.ceil(wait / 1000) + ' s';
        } else if (name === 'eat' || name === 'yum') {
          pose = name === 'yum' && t >= 5 ? 'happy' : odd ? 'eat' : 'idle';
          p = name === 'yum' && t >= 5 ? ['heart.png', 94] : [act.item + (t < 3 ? '.png' : '_2.png'), 178];
        } else if (name === 'refuse') {
          pose = t < 6 ? 'blink' : 'sad';
          x += t < 6 ? (odd ? 8 : -8) : 0;
          p = [act.item + '.png', 178 + t * 3];
        } else if (name === 'cure') {
          pose = t < 4 ? 'sad' : 'happy';
          p = t < 4 ? [act.item + '.png', 164] : ['heart.png', 100];
        } else if (name === 'trick') {
          pose = odd ? 'sp2' : 'sp1';
          hint = s.form < 2 ? TRICKS[s.sp] : Pet.FORMS[Pet.formId(s.sp, s.form)] + '!';
          if (s.sp === 0) x += odd ? 4 : -4;                              // sways
          if (s.sp === 1) x += (t >> 2) * 8 - 8;                          // pecks its way along
          if (s.sp === 2 || s.sp === 7) pose = t % 6 < 2 ? 'sp1' : 'sp2'; // aims, then holds
          if (s.sp === 3 && odd) y -= 6;
          if (s.sp === 4) x += (t < 6 ? t : 12 - t) * 6 - 18;             // slides there and back
          if (s.sp === 5) y -= [0, 4, 8, 4][t % 4];                       // floats
          if (s.sp === 6) { pose = t % 4 < 2 ? 'sp1' : 'sp2'; y -= t % 4 < 2 ? 0 : t % 4 === 2 ? 34 : 18; }
          if (s.sp === 7) x += pose === 'sp2' && odd ? 2 : 0;             // shakes while roaring
        } else if (act) {                                                 // love, grow
          pose = 'happy';
          y -= odd * 7;
          p = ['heart.png', 112 - t * 2];
        } else if (music && !need) {                                      // dances, also when it was asleep
          const b = frame % 8, own = (frame >> 3) % 4 === 3;              // its own trick every fourth round
          x += [0, 8, 14, 8, 0, -8, -14, -8][b];
          y -= odd * 8;
          pose = own ? (odd ? 'sp2' : 'sp1') : b === 2 || b === 6 ? 'happy' : odd ? 'walk1' : 'walk2';
          p = ['note.png', 100 - b * 3, (frame >> 3) % 2 ? 138 : 4];
        } else if (mood === 'walk') {
          const c = frame % 12;
          x = 14 + (c < 6 ? c : 12 - c) * 6;
          y -= odd * 4;
          pose = odd ? 'walk1' : 'walk2';
          hint = s.walk.done + ' / ' + s.walk.goal + ' steps';
        } else if (mood === 'sick') {
          pose = 'sad';
          p = ['drop.png', 100 + frame % 6 * 3];
          x += frame % 6 === 0 ? 2 : 0;
        } else if (mood === 'sleep') {
          pose = 'blink';
          p = ['zzz.png', 96 - (frame >> 1) % 3 * 4];
        } else if (mood === 'hungry' || mood === 'bored') {
          pose = 'sad';
          y += frame % 4 < 2 ? 0 : 2;
        } else {
          pose = mood === 'happy' && frame % 12 < 4 ? 'happy' : frame % 10 === 9 ? 'blink' : 'idle';
          y -= pose === 'happy' ? odd * 7 : 0;
          x += [0, 0, 7, 7, 0, 0, -7, -7][(frame >> 2) % 8];
        }

        const wx = s.wx || 1, still = wx < 4 || wx === 7;           // calm skies move slowly
        const real = nowSky.length === 2 && !!s.wx && night === skyDark && !Pet.skyNow(s, Date.now());
        if (real) nowSky.forEach((w, i) => show(w, !i || frame % 4 > 1));
        else nowSky.forEach((w) => show(w, false));
        if (!real) put(bg, { x: 0, y: SKY, w: 192, h: 192, src: 'w' + wx + (night ? 'n' : 'd') + (still ? frame >> 2 : frame) % LOOPS[wx] + '.png' });
        const form = Pet.formId(s.sp, s.form), look = src ? '' : { happy: 'h', sp2: 'h', blink: 'b', sad: 's' }[pose] || '';
        if (!src && (pose === 'eat' || pose === 'walk2')) y += 3;
        if (s.stage && s.lv >= 1 && !src && !look && frame % 4 === 1 && !act) y += 1;   // breathes
        x = Math.max(0, Math.min(192 - PW, x));
        put(pet, { x, y, w: PW, h: PH, src: src || 'p' + form + '.png' });
        if (look) { const e = EYES[form]; put(eyes, { x: x + e[0], y: y + e[1], w: e[2], h: e[3], src: 'e' + form + look + '.png' }); }
        show(eyes, !!look);
        if (p) put(prop, { x: p[2] || 4, y: p[1], w: 50, h: 50, src: p[0] });
        show(prop, !!p);

        const hours = Math.floor(Math.max(0, (s.died || Date.now()) - s.born) / 3600000);
        const age = hours < 24 ? hours + 'h' : Math.floor(hours / 24) + 'd ' + hours % 24 + 'h';
        const egg = s.stage === 0;
        put(title, { text: egg ? 'Egg' : s.name, color: COLORS[kind.rar] });
        put(info, { text: egg ? RARITY[kind.rar] + (Pet.isDark(minute() + (Pet.HATCH_MS - s.warm) / 60000) ? '  Night pet' : '  Day pet') : Pet.FORMS[form] + (s.died ? ' gone ' : ' Lv ' + s.lv + '  ') + age });
        put(msg, { text: note ? note.t : menu === 'food' ? 'What to eat?' : menu === 'meds' && !s.sick ? 'Pick a medicine' : menu === 'game' ? 'Play what?' : hint });
        const shown = items();
        slots.forEach((slot, i) => {
          const it = shown[i];
          show(slot.icon, !!it);
          put(slot.label, { text: it ? it.name : '' });
          if (it) put(slot.icon, { x: slot.x, y: slot.y, w: 56, h: 56, src: 'b_' + it.id + '.png' });
        });
      }

      function step() {
        frame++;
        if (nav) {
          navStep();
          if (nav) return refresh();
        }
        if (act && frame >= act.until) act = null;
        if (note && frame >= note.until) note = null;
        if (menu && frame >= menuUntil) menu = null;
        if (alertUntil) {
          if (frame >= alertUntil) { alertUntil = 0; try { hmApp.exit(); } catch (e) {} return; }
          if (frame % 6 === 1 && frame < 20) buzz(ALARM);
        }
        if (checkUi && checkUi.open && checkUi.done) closeCheck();
        if (checkUi && checkUi.open && frame % 10 === 0) greet();
        if (checkUi && checkUi.open && frame % 3 === 0) showCheck();
        if (frame % 30 === 0 && !(checkUi && checkUi.open)) askSong();
        if (!(checkUi && checkUi.open)) keepPhone();
        if (music && Date.now() - music.at > SONG_OLD) music = null;
        if (frame % 100 === 0 && readSky()) persist();
        const wasAlive = !s.died, was = s.stage, level = s.lv, last = s.last, walked = s.walk ? s.walk.done : 0;
        Pet.advance(s, Date.now(), minute());
        if (s.stage !== was && was === 0) { play('hatch', 10); note = null; if (!alertUntil) buzz(STRONG); }
        if (s.task && s.task.say && !note && !alertUntil) { say(s.task.say, 14); buzz(TURN_SOON); s.task.say = ''; persist(); }
        if (s.lv > level && !note) say('Level up! Now ' + s.lv, 12);
        if (s.died && wasAlive) { act = null; note = null; menu = null; }
        const found = Wild.tread(s, steps(), today());       // before the walk can end
        if (Pet.stepsNow(s, steps())) { Wild.note(s, 'walk', 1); play('love', 10); say('What a nice walk!'); buzz(STRONG); persist(); }
        else if (s.stage !== was || (s.stage && s.last !== last) || (s.walk && s.walk.done - walked >= 20)) persist();
        if (s.stage && !s.died && !alertUntil && !(checkUi && checkUi.open)) {
          if (found || s.foe) { draw(); refresh(); return openWild(); }
          if (s.seen !== s.form && !act) { draw(); refresh(); return openEvolve(); }
          if (!learnOff && !act && !menu && Wild.lesson(s)) { draw(); refresh(); return openLearn(); }
        }
        if (!act && !menu && !music && frame % 40 === 20 && !alertUntil) {          // shows off now and then
          const mood = Pet.mood(s, minute(), Date.now());
          if (mood === 'idle' || mood === 'happy') play('trick', 12);
        }
        draw();
        refresh();
      }

      s = load();
      phoneAt = 0; told = ''; post = []; bye = () => { if (!nav) tellPet('bye'); };
      if (!s) s = Pet.create(Date.now());
      // Opened by a reminder: buzz, and close again if nobody reacts.
      const late = Date.now() - s.due;
      const rang = s.due && late > -5000 && late < 60000;
      if (rang) alertUntil = 67;
      Pet.advance(s, Date.now(), minute());
      if (s.foe && !Wild.fair(s.foe)) s.foe = null;
      readSky();
      if (!s.died && s.due && late >= 60000) say('Missed an alert', 20);     // the band never opened us
      persist();
      askSong();
      navOff = false; learnOff = false;
      if (s.risk) {                                         // the band went down while opening navigation
        s.crash = s.risk; s.risk = 0; s.nav = 0;
        navOff = true;
        say('Navigation stopped', 20);
        persist();
      }
      if (s.nav && Date.now() - s.nav < RESUME) openNav(25000);   // back after the screen went off
      resume();
    },

    onDestroy() {
      if (s && bye) { try { bye(); } catch (e) {} }
      Link.stop();
      if (loop !== null) timer.stopTimer(loop);
      if (s) { s.risk = 0; if (nav) { s.nav = Date.now(); s.off = Math.round((nav.tick - nav.since) / 1000); } plan(s, minuteNow(), nav ? 600000 : 0); save(s); }
      nav = null;
      try { hmApp.unregisterGestureEvent(); } catch (e) {}
      try { buzzer.stop(); } catch (e) {}
      try { hmSetting.setBrightScreenCancel(); } catch (e) {}
    }
  });
})();
