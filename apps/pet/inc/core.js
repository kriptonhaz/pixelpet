// Pet rules. No device calls here, so days of play can be tested offline.
const Pet = (() => {
  const TICK = 600000;            // simulate in 10 minute steps
  const HATCH_MS = 180000;        // 3 minutes, each tap counts for 10 s
  const TAP_MS = 10000;
  const EGGS = 8, HALL = 12;      // spare eggs, remembered pets
  const TOP_LEVEL = 50, WINS = 50;  // the legend form needs level 40 and this many wins
  // Every 10 good minutes give 1 XP, so care alone reaches level 10 in a day, 20 in three.
  const xpFor = (lv) => lv < 10 ? 16 : lv < 20 ? 29 : 29 + (lv - 19) * 6;
  // Forms of each species: baby, teen, then the adults (joyful, mighty, shadow,
  // rain, sun, rare) and the legend.
  const FORMS = ('Budling Sprigg Florabel Robur Spinoir Nymphea Solara Lunaflor Arborion ' +
    'Pipkin Gallito Pavonis Casquor Corvane Aquanas Fenixo Paradisa Aquilor ' +
    'Lagarti Geckar Iridon Terradon Umbrax Rivadon Dunazar Prismar Regalisk ' +
    'Miu Gatito Suerte Tigrano Nocturra Pescari Leonis Gemelis Leorex ' +
    'Pebblin Polaro Fiesto Imperon Orcanis Marejo Tropico Borealis Tridentus ' +
    'Lotlet Axolin Coralia Pantanor Abyssum Pluvia Magmaro Perla Oceanus ' +
    'Foxlet Rojizo Carmina Lupanor Sombrel Rociel Brasel Argenta Septima ' +
    'Draclet Dracano Arcoiris Montaro Tenebrax Tempesta Vulcanor Stellaris Aeternus ' +
    'Glimmoss Strigon Lampyro Hexamew Somnolo Medulume Fantasma Falenor').split(' ');        // the last eight are the night forms

  // w: chance out of 100. hunger/bored: speed factors. love/hate: food indexes.
  const SPECIES = [
    { name: 'Sprout', w: 20, rar: 0, hunger: 0.85, bored: 1, love: [9, 2], hate: [6],
      names: ['Basil', 'Clover', 'Fern', 'Verde', 'Olive', 'Moss'] },
    { name: 'Chick', w: 20, rar: 0, hunger: 1.1, bored: 1, love: [3, 5], hate: [11],
      names: ['Pico', 'Kiko', 'Pollo', 'Sunny', 'Nugget', 'Popo'] },
    { name: 'Gecko', w: 20, rar: 0, hunger: 0.8, bored: 0.85, love: [4, 1], hate: [5],
      names: ['Iggy', 'Gekko', 'Zilo', 'Lizzo', 'Rango', 'Verdi'] },
    { name: 'Cat', w: 12, rar: 1, hunger: 1, bored: 1.25, love: [4, 10], hate: [2, 9],
      names: ['Mochi', 'Gatsby', 'Miko', 'Luna', 'Tofu', 'Felix'] },
    { name: 'Penguin', w: 12, rar: 1, hunger: 1.15, bored: 0.9, love: [4, 9], hate: [3],
      names: ['Pingu', 'Frosti', 'Waddle', 'Koko', 'Nieve', 'Tux'] },
    { name: 'Axolotl', w: 6, rar: 2, hunger: 0.9, bored: 0.9, love: [4, 11], hate: [8],
      names: ['Lotl', 'Axo', 'Bubu', 'Sakura', 'Pinky', 'Marin'] },
    { name: 'Fox', w: 6, rar: 2, hunger: 1.1, bored: 1.3, love: [0, 6], hate: [10],
      names: ['Kitsu', 'Foxi', 'Ruby', 'Ember', 'Zorro', 'Rusty'] },
    { name: 'Dragon', w: 4, rar: 3, hunger: 1.3, bored: 1.1, love: [6, 7], hate: [9],
      names: ['Ignis', 'Drako', 'Vulkan', 'Smolder', 'Draco', 'Fuego'] }
  ];
  const SOUND = ['Mo', 'Ki', 'Bo', 'Lu', 'Ze', 'Pi', 'Chi', 'Ru', 'Nu', 'To', 'Gi', 'Mi'];
  const END = ['chi', 'mo', 'ko', 'lu', 'ru', 'bi', 'po', 'na', 'zu', 'ppi', 'to', 'mbo'];

  const FOODS = [                 // junk food fills best but raises the risk of illness
    { id: 'apel', name: 'Apple', fill: 15 }, { id: 'pisang', name: 'Banana', fill: 18 },
    { id: 'semangka', name: 'Melon', fill: 12 }, { id: 'nasi', name: 'Rice', fill: 35 },
    { id: 'ikan', name: 'Fish', fill: 28 }, { id: 'roti', name: 'Bread', fill: 22 },
    { id: 'burger', name: 'Burger', fill: 40, junk: 2 }, { id: 'pizza', name: 'Pizza', fill: 35, junk: 2 },
    { id: 'kentang', name: 'Fries', fill: 25, junk: 1 }, { id: 'air', name: 'Water', fill: 5 },
    { id: 'susu', name: 'Milk', fill: 14 }, { id: 'boba', name: 'Boba', fill: 16, junk: 1 }
  ];
  const MEDS = [{ id: 'suntik', name: 'Shot' }, { id: 'tablet', name: 'Pill' }, { id: 'sirup', name: 'Syrup' }];
  const ILLS = ['My wound hurts...', 'I have a fever...', 'Achoo! A cold...']; // cured by MEDS of same index
  // Weather from the phone. risk: how much likelier illness gets, ill: which one.
  // enjoy: species that like it and are safer instead.
  const WEATHER = [
    { name: 'No data', risk: 1 }, { name: 'Sunny', risk: 1 },
    { name: 'Hot', risk: 2, ill: 1, enjoy: [2, 7] }, { name: 'Cloudy', risk: 1 },
    { name: 'Rain', risk: 2.5, ill: 2, enjoy: [0, 5] }, { name: 'Storm', risk: 3.5, ill: 2, enjoy: [5] },
    { name: 'Snow', risk: 2.5, ill: 2, enjoy: [4] }, { name: 'Fog', risk: 1.5, ill: 2 }
  ];
  //              index of the band's own forecast table, 0..28 -> WEATHER
  const FORECAST = [3, 4, 6, 1, 3, 4, 6, 4, 6, 6, 5, 7, 6, 7, 7, 5, 6, 7, 5, 4, 5, 5, 7, 7, 5, 0, 3, 4, 1];
  const HOT = 33;
  const PLAY_FUN = 70;            // games cheer up to here, only walks go further
  const GOALS = [0, 100, 200, 300]; // real steps per walk
  const MAX_AWAY = 14 * 86400000;
  const FATAL = 1440;             // minutes of neglect that end a life
  const LOOKAHEAD = 288;          // plan reminders up to 2 days ahead
  const NAG = 3 * 3600000;        // repeat an ignored reminder

  const NAP = [540, 960], DUSK = 1080, AWAKE = 30 * 60000;   // a night pet's sleep; nightfall; how long a woken pet stays up

  // Number of a form in FORMS: nine per species, then the night forms (form 9).
  const formId = (sp, form) => form === 9 ? 72 + sp : sp * 9 + form;

  const clamp = (n) => Math.max(0, Math.min(100, n));

  const heat = (k, high) => (k === 1 || k === 3) && high >= HOT && high < 60 ? 2 : k;
  const weather = (index, high) => heat(FORECAST[index] || 0, high);

  // Weather sent by the phone app: W|kind|now|high|minutes old|town|sunset|kind,high,low;...
  // Kept in the save as { k, t, h, c, s, d, at }. W|0 means: use the band's own.
  const SKY_OLD = 3 * 3600000;
  function skyFrom(f, now) {
    const n = f.slice(1, 5).map(Number), ok = (k) => k >= 1 && k <= 7 && k % 1 === 0;
    if (f.length < 8 || !ok(n[0]) || !n.every(isFinite)) return null;
    const d = f[7].split(';').map((x) => x.split(',').map(Number)).filter((x) => x.length === 3 && ok(x[0]) && x.every(isFinite)).slice(0, 7);
    return { k: heat(n[0], n[2]), t: n[1], h: n[2], c: f[5].slice(0, 20), s: f[6].slice(0, 5), d, at: now - Math.max(0, n[3]) * 60000 };
  }
  const skyNow = (s, now) => s.sky && Math.abs(now - s.sky.at) < SKY_OLD ? s.sky : null;

  function enjoys(s) { return (WEATHER[s.wx].enjoy || []).indexOf(s.sp) >= 0; }

  // want: species of the chosen egg; left out, it is a surprise.
  function create(now, want) {
    return upgrade({ want, v: 1, n: 0, stage: 0, warm: 0, grow: 0, food: 70, fun: 70, sick: 0,
             born: now, last: now, seed: now % 2147483646 + 1, walk: null, lv: 1, xp: 0, form: 0, seen: 0 });
  }

  // Fields added after the first release: bad = minutes of neglect, died = time
  // of death or 0, alarm/due = pending reminder, mute = reminders off.
  function upgrade(s) {
    // sp = species, taste = likes per food (0 no, 1 fine, 2 loves), rate/drain =
    // personal hunger and boredom speed, ate = last food, ill = kind of illness.
    if (!s) return s;
    const extra = { bad: 0, died: 0, alarm: -1, due: 0, mute: 0, ate: -1, junk: 0, ill: 0, wx: 0 };
    Object.keys(extra).forEach((k) => { if (s[k] === undefined) s[k] = extra[k]; });
    if (!s.hi || s.hi.length < 3) s.hi = [0, 0, 0];                          // best score per game
    if (s.sp === undefined) {
      s.sp = s.want !== undefined ? s.want : s.stage === 0 ? rollSpecies(s) : 0;          // pets from older versions are Tunas
      const kind = SPECIES[s.sp];
      s.taste = FOODS.map((f, i) => {
        const r = random(s);
        return kind.love.indexOf(i) >= 0 ? 2 : kind.hate.indexOf(i) >= 0 ? 0 : r < 0.2 ? 2 : r < 0.45 ? 0 : 1;
      }).join('');
      s.rate = kind.hunger * (0.85 + random(s) * 0.3);
      s.drain = kind.bored * (0.85 + random(s) * 0.3);
      rename(s);
    }
    return grown(s);
  }

  // Fields of 2.0. lv/xp = level, form = 0..8, seen = form last shown on screen;
  // ticks/neg/wet/hot = 10 minute steps lived, neglected, in rain, in heat; joy and
  // might = play and effort; blem = was ever ill or neglected; hurt = wounds in %.
  // dw/df = album of wild kinds and pet forms: 0 unknown, 1 met, 2 beaten or raised.
  function grown(s) {
    const extra = { ticks: 0, neg: 0, wet: 0, hot: 0, joy: 0, might: 0, blem: 0, hurt: 0, wins: 0, kills: 0, dry: 0,
      city: 0, spot: 0, tread: -1, risk: 0, crash: 0, foe: null, week: 0, trek: 0, boss: 0, slain: '', night: 0, woke: 0 };
    Object.keys(extra).forEach((k) => { if (s[k] === undefined) s[k] = extra[k]; });
    if (s.next === undefined) {                             // before 2.1 most kinds looked alike; keep only those that stayed
      s.next = 50;
      s.foe = null;
      if (s.dw) s.dw = s.dw.split('').map((c, i) => [1, 8, 21, 27, 36, 46, 53, 63].indexOf(i) >= 0 ? c : '0').join('');
    }
    if (!s.dw) s.dw = '0'.repeat(64);
    if (!s.df) s.df = '0'.repeat(80);
    if (s.df.length === 72) s.df += '0'.repeat(8);          // before the night forms of 2.4
    if (s.lv === undefined) {                               // raised in an older version: keeps what it earned
      s.lv = 1; s.xp = 0; s.blem = 1; s.form = 0;
      const adult = s.hi.some((n) => n > 5) ? 2 : 3;
      let xp = Math.floor(s.grow / 10);
      const least = s.stage === 3 ? 20 : s.stage === 2 ? 10 : 1;
      while (s.lv < least || (xp >= xpFor(s.lv) && s.lv < 25)) { xp = Math.max(0, xp - xpFor(s.lv)); s.lv++; }
      s.xp = Math.min(xp, xpFor(s.lv) - 1);
      if (s.stage === 1 && s.lv >= 10) s.stage = 2;
      if (s.stage === 2 && s.lv >= 20) s.stage = 3;
      s.form = s.stage === 3 ? adult : s.stage === 2 ? 1 : 0;
      s.seen = s.form;
      if (s.stage > 0) [0, 1, s.form].forEach((f) => { if (f <= s.form) own(s, f); });
    }
    delete s.want;
    if (!s.sky || !WEATHER[s.sky.k] || typeof s.sky.at !== 'number' || !Array.isArray(s.sky.d)) s.sky = null;
    // Yours rather than the pet's: spare eggs (species), past pets, today's quests.
    if (!Array.isArray(s.eggs) || s.eggs.length > EGGS || !s.eggs.every((e) => !!SPECIES[e])) s.eggs = [];
    if (!Array.isArray(s.hall) || !s.hall.every((h) => h && typeof h.n === 'string' && !!FORMS[h.f])) s.hall = [];
    if (s.task && !(Array.isArray(s.task.list) && typeof s.task.day === 'number')) s.task = null;
    if (s.pick === undefined || s.pick > s.eggs.length) s.pick = 0;
    if (!s.moves) {                                         // skills before 2.2 followed from level and form
      const old = s.stage > 0 && s.lv >= 12;
      s.moves = [0]; s.told = 0;
      if (old) { s.moves.push(s.sp + 1); s.told += 1; }
      if (old && s.form > 1) { s.moves.push(7 + s.form); s.told += 4; }
      if (s.form === 8) s.told += 64;
    }
    return s;
  }

  function mark(s, book, i, v) {
    if (Number(s[book][i]) < v) s[book] = s[book].slice(0, i) + v + s[book].slice(i + 1);
  }
  function own(s, form) { mark(s, 'df', formId(s.sp, form), 2); }

  function gain(s, n) {
    if (s.died || s.stage === 0) return;
    s.xp += n;
    while (s.lv < TOP_LEVEL && s.xp >= xpFor(s.lv)) { s.xp -= xpFor(s.lv); s.lv++; }
    if (s.lv >= TOP_LEVEL) s.xp = 0;
    const to = (form, stage) => { s.form = form; s.stage = stage; own(s, form); };
    if (s.form === 0 && s.lv >= 10) to(1, 2);
    if (s.form === 1 && s.lv >= 20) to(adultOf(s), 3);
    if (s.form > 1 && s.form !== 8 && s.lv >= 40 && s.wins >= WINS) to(8, 3);
  }

  // How the pet was treated decides what it becomes.
  function adultOf(s) {
    const part = (n) => n / Math.max(1, s.ticks);
    if (!s.blem && random(s) < 0.125) return 7;
    if (part(s.neg) >= 0.1) return 4;
    if (part(s.wet) >= 0.4 && s.wet >= s.hot) return 5;
    if (part(s.hot) >= 0.4) return 6;
    if (s.night) return 9;
    return s.might > s.joy ? 3 : 2;
  }

  // An egg for the collection; odds are per rarity. Returns the species or -1 when full.
  function findEgg(s, odds) {
    let r = random(s) * odds.reduce((a, b) => a + b, 0), rar = 0;
    while (rar < 3 && r >= odds[rar]) r -= odds[rar++];
    const list = SPECIES.map((k, i) => i).filter((i) => SPECIES[i].rar === rar), sp = list[Math.floor(random(s) * list.length)];
    if (s.eggs.length >= EGGS) return -1;
    s.eggs.push(sp);
    return sp;
  }

  // Ends this life and starts the next. pick: 0 a surprise egg, else spare egg
  // number pick. gift: a skill of a pet that died, known from birth.
  function reborn(s, now, pick, gift) {
    const sp = pick > 0 ? s.eggs[pick - 1] : undefined, next = create(now, sp);
    ['n', 'mute', 'alarm', 'dw', 'df', 'kills', 'city', 'spot', 'week', 'trek', 'boss', 'tread', 'hi', 'crash', 'kept', 'off', 'sky', 'eggs', 'hall', 'task'].forEach((k) => { next[k] = s[k]; });
    if (sp !== undefined) next.eggs = s.eggs.filter((e, i) => i !== pick - 1);
    if (s.stage > 0) {
      next.hall = s.hall.concat([{ n: s.name, f: formId(s.sp, s.form), l: s.lv, h: Math.floor(((s.died || now) - s.born) / 3600000), w: s.wins, by: s.died ? s.slain || '-' : '' }]);
      if (next.hall.length > HALL) {                        // the lowest level makes room
        let low = 0;
        next.hall.forEach((h, i) => { if (h.l < next.hall[low].l) low = i; });
        next.hall.splice(low, 1);
      }
    }
    if (s.died && gift > 0 && s.moves.indexOf(gift) >= 0) next.moves = [0, gift];
    return next;
  }

  function rollSpecies(s) {
    let r = random(s) * 100, i = 0;
    while (i < SPECIES.length - 1 && r >= SPECIES[i].w) r -= SPECIES[i++].w;
    return i;
  }

  function pick(s, list) { return list[Math.floor(random(s) * list.length)]; }

  function rename(s) {
    const old = s.name;
    do {
      s.name = random(s) < 0.5 ? pick(s, SPECIES[s.sp].names) : pick(s, SOUND) + pick(s, END);
    } while (s.name === old);
  }

  function random(s) {
    s.seed = s.seed * 16807 % 2147483647;
    return s.seed / 2147483647;
  }

  // Quiet hours, 22 to 7: never a reminder, and every pet needs little.
  const dayMinute = (m) => (m % 1440 + 1440) % 1440;
  function isNight(minuteOfDay) {
    const m = dayMinute(minuteOfDay);
    return m < 420 || m >= 1320;
  }
  // Dark outside, 18 to 7. Eggs that hatch now become night pets.
  function isDark(minuteOfDay) {
    const m = dayMinute(minuteOfDay);
    return m < 420 || m >= DUSK;
  }
  function bedtime(s, minuteOfDay) {
    const m = dayMinute(minuteOfDay);
    return s.night ? m >= NAP[0] && m < NAP[1] : isNight(m);
  }
  // Caring for a sleeping pet wakes it for a while, and it minds.
  function wake(s, minuteOfDay, now) {
    if (s.stage === 0 || mood(s, minuteOfDay, now) !== 'sleep') return false;
    s.fun = clamp(s.fun - 8);
    s.woke = now + AWAKE;
    return true;
  }

  function tick(s, minuteOfDay) {
    const night = isNight(minuteOfDay), nap = s.night && bedtime(s, minuteOfDay);
    const swing = 0.5 + random(s);                        // hunger comes in waves
    s.food = clamp(s.food - (night ? 0.4 : !s.night ? 1.6 : nap ? 1 : 1.9) * s.rate * swing);
    if (!night) {
      s.fun = clamp(s.fun - (s.sick ? 1.7 : 1.2) * (!s.night ? 1 : nap ? 0.5 : 1.3) * s.drain);
    }
    // Illness can strike at any moment; neglect and junk food make it likelier.
    const sky = WEATHER[s.wx];
    const risk = ((s.food < 20 || s.fun < 20 ? 0.025 : 0.003) + s.junk * 0.002) * (enjoys(s) ? 0.7 : sky.risk);
    s.junk = Math.max(0, s.junk - 0.05);
    if (!s.sick && random(s) < (night ? risk / 3 : risk)) {
      s.sick = random(s) < 0.6 ? 1 : 2;
      s.ill = Math.floor(random(s) * 3);
      if (sky.ill && random(s) < 0.6) s.ill = sky.ill;
    }
    const harm = (s.food <= 0 ? 10 : 0) + (s.sick ? 10 : 0);
    s.bad = Math.max(0, s.bad + (harm || -20));
    if (s.bad >= FATAL) { s.died = s.last; s.walk = null; return; }
    s.ticks++;
    if (harm || s.food < 10) s.neg++;
    if (s.wx === 4 || s.wx === 5) s.wet++;
    if (s.wx === 2) s.hot++;
    if (harm) s.blem = 1;
    s.hurt = Math.max(0, s.hurt - (bedtime(s, minuteOfDay) ? 12 : 8));        // wounds heal, faster asleep
    if (!harm) { s.grow += 10; gain(s, 1); }
  }

  // Catch up with real time. minuteOfDay is the local time at `now`.
  function advance(s, now, minuteOfDay) {
    const before = s.form + s.stage;
    if (s.died) return false;
    if (now < s.last) s.last = now;                       // clock moved back
    if (now - s.last > MAX_AWAY) s.last = now - MAX_AWAY;
    if (s.stage === 0) {
      const need = HATCH_MS - s.warm, dt = now - s.last;
      if (dt < need) { s.warm += dt; s.last = now; return false; }
      s.last += Math.max(0, need);
      s.warm = HATCH_MS;
      s.stage = 1;
      s.night = isDark(minuteOfDay - (now - s.last) / 60000) ? 1 : 0;
      own(s, 0);
    }
    while (!s.died && now - s.last >= TICK) {
      s.last += TICK;
      tick(s, minuteOfDay - (now - s.last) / 60000);
    }
    return s.form + s.stage !== before;
  }

  function warm(s) { if (s.stage === 0) s.warm += TAP_MS; }

  function feed(s, i) {
    if (s.died) return 'dead';
    if (s.stage === 0) return 'egg';
    if (s.sick) return 'sick';
    if (s.food >= 95) return 'full';
    const f = FOODS[i], like = Number(s.taste[i]);
    let refuse = like === 2 ? 0 : like === 1 ? 0.12 : 0.8;
    if (like === 1 && s.ate === i) refuse += 0.25;        // the same thing again?
    if (s.food < 15) refuse *= 0.4;                       // hungry pets are less picky
    const cool = s.wx === 2 && (f.id === 'air' || f.id === 'semangka'); // just right on a hot day
    if (cool) refuse = 0;
    if (random(s) < refuse) return 'no';
    s.ate = i;
    s.food = clamp(s.food + f.fill * (like === 2 ? 1.25 : 1));
    s.fun = clamp(s.fun + (like === 2 ? 8 : like === 1 ? 1 : -4) + (cool ? 5 : 0));
    s.junk = Math.min(10, s.junk + (f.junk || 0));
    s.hurt = Math.max(0, s.hurt - 5);
    if (like === 2) gain(s, 1);
    return like === 2 ? 'love' : like === 1 ? 'ok' : 'meh';
  }

  function cure(s, med) {
    if (s.died) return 'dead';
    if (s.stage === 0) return 'egg';
    if (!s.sick) return 'healthy';
    if (med !== s.ill) { s.fun = clamp(s.fun - 5); return 'wrong'; }
    s.sick--;
    if (s.sick) return 'more';
    s.fun = clamp(s.fun + 10);
    return 'ok';
  }

  function toggleWalk(s, steps) {
    if (s.died) return 'dead';
    if (s.stage === 0) return 'egg';
    if (s.walk) { s.walk = null; return 'stop'; }
    if (s.sick) return 'sick';
    s.walk = { last: steps, done: 0, goal: GOALS[s.stage] };
    return 'ok';
  }

  // Returns true when the walk goal has just been reached.
  function stepsNow(s, steps) {
    const w = s.walk;
    if (!w || steps === w.last) return false;
    let d = steps - w.last;
    if (d < 0) d = steps;                                 // counter resets at midnight
    w.last = steps;
    d = Math.min(d, w.goal - w.done);
    w.done += d;
    s.fun = clamp(s.fun + d * 50 / w.goal);
    if (w.done < w.goal) return false;
    s.walk = null;
    s.fun = clamp(s.fun + 10);
    s.might += 3;
    gain(s, 10);
    return true;
  }

  function canPlay(s) {
    if (s.died) return 'dead';
    if (s.stage === 0) return 'egg';
    if (s.sick) return 'sick';
    return s.food < 15 ? 'weak' : 'ok';
  }

  // Books a finished game. Returns true for a new record.
  function played(s, game, score) {
    if (score > 0) {
      s.food = clamp(s.food - 3);
      s.fun = Math.max(s.fun, Math.min(PLAY_FUN, s.fun + 5 + score));
      s.joy++;
      gain(s, Math.min(3, Math.ceil(score / 5)));
    }
    if (score <= s.hi[game]) return false;
    s.hi[game] = score;
    return true;
  }

  // The meters are hidden, so the pet drops a hint before things get serious.
  function hunch(s) {
    if (health(s) < 75) return 'weak';
    if (s.food < 50 && s.food <= s.fun) return 'peckish';
    return s.fun < 50 ? 'restless' : '';
  }

  const health = (s) => clamp(100 - s.bad * 100 / FATAL);

  function needs(s) {
    if (s.died) return ['dead'];
    const n = [];
    if (s.stage === 0) return n;
    if (health(s) < 50) n.push('danger');
    if (s.sick) n.push('sick');
    if (s.food < 30) n.push('hungry');
    if (s.fun < 30) n.push('bored');
    return n;
  }

  // Milliseconds until the pet next deserves a reminder, or -1. The game is
  // deterministic, so playing a copy forward gives the exact moment.
  function nextAlert(s, now, minuteOfDay) {
    if (s.died) return -1;
    if (s.stage === 0) return Math.max(0, HATCH_MS - s.warm);
    const f = JSON.parse(JSON.stringify(s)), known = needs(s);
    for (let i = 0; i < LOOKAHEAD; i++) {
      const wait = f.last + TICK - now, at = minuteOfDay + wait / 60000, night = isNight(at);
      f.last += TICK;
      if (!f.died) tick(f, at);
      if (night || wait < 0) continue;
      const n = needs(f);
      if (n.length && (wait >= NAG || n.some((x) => known.indexOf(x) < 0))) return wait;
    }
    return -1;
  }

  function mood(s, minuteOfDay, now) {
    if (s.died) return 'dead';
    if (s.walk) return 'walk';
    if (s.sick) return 'sick';
    // A night pet naps while you are up, so real needs wake it.
    if (bedtime(s, minuteOfDay) && now >= s.woke && !(s.night && (s.food < 30 || s.fun < 30))) return 'sleep';
    if (s.food < 30) return 'hungry';
    if (s.fun < 30) return 'bored';
    return s.food > 70 && s.fun > 70 ? 'happy' : 'idle';
  }

  function valid(s) {
    const num = (k) => typeof s[k] === 'number' && isFinite(s[k]);
    return !!s && s.v === 1 && ['n', 'stage', 'warm', 'grow', 'food', 'fun', 'sick', 'born', 'last', 'seed',
      'bad', 'died', 'alarm', 'due', 'mute'].every(num)
      && ['ate', 'junk', 'ill', 'sp', 'rate', 'drain', 'wx'].every(num) && !!SPECIES[s.sp] && !!WEATHER[s.wx]
      && Array.isArray(s.hi) && s.hi.length === 3 && s.hi.every((n) => typeof n === 'number')
      && typeof s.name === 'string' && typeof s.taste === 'string' && s.taste.length === FOODS.length
      && ['lv', 'xp', 'form', 'seen', 'ticks', 'neg', 'wet', 'hot', 'joy', 'might', 'blem', 'hurt', 'wins', 'kills', 'dry', 'city', 'spot',
        'next', 'risk', 'crash', 'tread', 'week', 'trek', 'boss', 'night', 'woke'].every(num) && s.lv >= 1 && s.lv <= TOP_LEVEL && s.form >= 0 && s.form <= 9
      && typeof s.told === 'number' && Array.isArray(s.moves) && s.moves.length >= 1 && s.moves.length <= 3 && s.moves.every((m) => m >= 0 && m <= 45 && m % 1 === 0)
      && /^[012]{64}$/.test(s.dw) && /^[012]{80}$/.test(s.df)
      && s.stage >= 0 && s.stage <= 3 && (s.stage === 0 ? s.form === 0 : s.stage === Math.min(3, s.form + 1));
  }

  return { EGGS, findEgg, reborn, FORMS, xpFor, gain, mark, random, clamp, HATCH_MS, SPECIES, FOODS, MEDS, ILLS, WEATHER, FORECAST, weather, heat, skyFrom, skyNow, enjoys, canPlay, played, hunch, create, advance, warm, feed, cure, rename, toggleWalk, stepsNow, mood, needs, nextAlert, health,
           formId, isNight, isDark, bedtime, wake, upgrade, valid };
})();
