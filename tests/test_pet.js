// Rules plus the real page code, run against a mock band with fake time, steps and files.
// Optional argument: directory for screen dumps used to render previews.
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const { execFileSync } = require('child_process');
const root = __dirname + '/../', dir = root + 'apps/pet/', out = process.argv[2];
const core = fs.readFileSync(dir + 'inc/core.js', 'utf8'), gameSrc = fs.readFileSync(dir + 'inc/games.js', 'utf8'), linkSrc = fs.readFileSync(dir + 'inc/link.js', 'utf8');
const [Pet, Wild] = vm.runInNewContext(core + fs.readFileSync(dir + 'inc/wild.js', 'utf8') + ';[Pet, Wild]');
const assets = new Set(execFileSync('unzip', ['-Z1', root + 'dist/pet.bin']).toString().split('\n')
  .filter(n => n.startsWith('assets/')).map(n => n.slice(7)));
const MIN = 60000, H = 60 * MIN, T0 = 1.8e12;
const N = 100, seeds = f => { for (let i = 0; i < N; i++) f(Pet.create(T0 + i * 7919777), i); };
// Offers foods, best liked first, until nothing more is needed.
const care = p => {
  let tries = 0;
  while (p.sick && tries++ < 50) Pet.cure(p, p.ill);
  const order = Pet.FOODS.map((f, i) => i).sort((a, b) => p.taste[b] * 100 + Pet.FOODS[b].fill - p.taste[a] * 100 - Pet.FOODS[a].fill);
  while (p.food < 85 && tries++ < 50) Pet.feed(p, order[tries % 3]);
  p.fun = Math.max(p.fun, 75);
};

// --- rules ---
{
  let s = Pet.create(T0);
  assert.equal(Pet.feed(s, 0), 'egg'); assert.equal(Pet.cure(s, 0), 'egg');
  assert(!Pet.advance(s, T0 + 2 * MIN, 600)); assert(Pet.advance(s, T0 + 3 * MIN, 600)); assert.equal(s.stage, 1);
  // one long absence equals many short visits
  const a = Pet.create(T0), b = Pet.create(T0);
  for (let m = 1; m <= 1200; m++) Pet.advance(a, T0 + m * MIN, (600 + m) % 1440);
  Pet.advance(b, T0 + 1200 * MIN, (600 + 1200) % 1440);
  assert.equal(JSON.stringify(a), JSON.stringify(b));

  const kinds = new Set(), ills = new Set(), deaths = [], hungry = Pet.SPECIES.map(() => []);
  seeds(p => {
    kinds.add(p.sp); assert(Pet.valid(p)); assert(p.name.length <= 9, p.name);
    for (const i of Pet.SPECIES[p.sp].love) assert.equal(p.taste[i], '2');
    for (const i of Pet.SPECIES[p.sp].hate) assert.equal(p.taste[i], '0');
    const old = p.name; Pet.rename(p); assert.notEqual(p.name, old);
    let teen, adult;                                        // cared for: grows up in about 3 days
    for (let h = 1; h < 24 * 6 && !adult; h++) {
      Pet.advance(p, p.born + h * H, (600 + h * 60) % 1440);
      if (p.sick) ills.add(p.ill);
      care(p); assert(p.food >= 50 && !p.sick, 'could not be fed');
      if (p.stage >= 2 && !teen) teen = h; if (p.stage === 3) adult = h;
    }
    assert(teen >= 18 && teen <= 32 && adult >= 60 && adult <= 84, `${teen} ${adult}`);
  });
  assert.equal(kinds.size, 8); assert.equal(ills.size, 3);
  seeds(p => {                                              // ignored: hunger speed varies, then it dies
    const b = p.born; let h = 0, empty = 0;
    while (!p.died && h < 200) { Pet.advance(p, b + ++h * H, (600 + h * 60) % 1440); if (!empty && p.food < 30) empty = h; }
    hungry[p.sp].push(empty); deaths.push(h); assert(Pet.valid(p));
    for (const f of [x => Pet.feed(x, 0), x => Pet.cure(x, 0), x => Pet.toggleWalk(x, 0)]) assert.equal(f(p), 'dead');
    const frozen = JSON.stringify(p); Pet.advance(p, b + 900 * H, 0); assert.equal(JSON.stringify(p), frozen);
    assert.equal(Pet.nextAlert(p, b, 0), -1);
  });
  assert(Math.min(...deaths) > 13 && Math.max(...deaths) < 60, deaths.join());
  console.log('ignored pets die after', Math.min(...deaths), '-', Math.max(...deaths), 'h; first hungry after',
    Pet.SPECIES.map((k, i) => k.name + ' ' + Math.min(...hungry[i]) + '-' + Math.max(...hungry[i])).join(', '));

  // night pets: same care, awake after dark, quiet while people sleep
  { const life = []; let worst = 100, count = 0, naps = 0;
    seeds(p => { Pet.advance(p, p.born + 3 * MIN, 1203); assert.equal(p.stage, 1); assert.equal(p.night, 1); const q = JSON.parse(JSON.stringify(p)); let h = 0;
      while (!p.died && h < 200) Pet.advance(p, p.born + ++h * H, (1200 + h * 60) % 1440); life.push(h);
      const at = x => (1200 + (x - q.born) / MIN) % 1440; let t = q.born + 3 * MIN;
      while (t < q.born + 10 * 24 * H) { const w = Pet.nextAlert(q, t, at(t)); assert(w >= 0); t += w + 15000; Pet.advance(q, t, at(t)); assert(!q.died); assert(!Pet.isNight(at(t - 15000)), 'quiet hours'); assert(Pet.needs(q).length); assert.notEqual(Pet.mood(q, at(t), t), 'sleep'); worst = Math.min(worst, Pet.health(q)); count++; care(q); if (Pet.bedtime(q, at(t))) naps++; }
      assert.equal(q.stage, 3); assert(Pet.valid(q)); });
    assert(Math.min(...life) > 13 && Math.max(...life) < 60, life.join()); console.log('night pets: ignored die after', Math.min(...life), '-', Math.max(...life), 'h | lowest health', Math.round(worst), '| reminders per day', (count / N / 10).toFixed(1), '| during its nap', (naps / N / 10).toFixed(1));
    const hatch = m => { const e = Pet.create(T0); Pet.advance(e, T0 + 3 * MIN, m); return e.night; }; assert.deepEqual([419, 420, 1079, 1080, 0].map(hatch), [1, 0, 0, 1, 1]);
    const late = Pet.create(T0); Pet.advance(late, T0 + 10 * H, 1080 + 9 * 60); assert.equal(late.night, 0, 'the moment of hatching counts, not of looking');
    const z = Pet.create(T0); Object.assign(z, { stage: 1, night: 1 }); assert.equal(Pet.mood(z, 700, T0), 'sleep'); assert.notEqual(Pet.mood(z, 1400, T0), 'sleep'); const f = z.fun; assert(Pet.wake(z, 700, T0)); assert.equal(z.fun, f - 8); assert(!Pet.wake(z, 700, T0 + MIN)); assert.notEqual(Pet.mood(z, 700, T0 + 29 * MIN), 'sleep'); assert.equal(Pet.mood(z, 700, T0 + 31 * MIN), 'sleep'); }

  // food reactions
  const tally = (like, prep) => { const r = {}; for (let i = 0; i < 2000; i++) {
    const p = Pet.create(T0 + i * 7919777); p.stage = 1; p.food = 50; p.form = 0; p.taste = String(like).repeat(12); if (prep) prep(p);
    const x = Pet.feed(p, 3); r[x] = (r[x] || 0) + 1; assert(x === 'no' ? p.food === 50 : p.food > 50 || prep); } return r; };
  assert.deepEqual(tally(2), { love: 2000 });
  const fine = tally(1), hate = tally(0), again = tally(1, p => { p.ate = 3; });
  assert(fine.no > 180 && fine.no < 300); assert(hate.no > 1500 && hate.no < 1700); assert(again.no > 650 && again.no < 830);
  // medicine must match the illness
  s = Pet.create(T0); s.stage = 1; assert.equal(Pet.cure(s, 0), 'healthy');
  s.sick = 2; s.ill = 1; assert.equal(Pet.feed(s, 0), 'sick'); assert.equal(Pet.cure(s, 0), 'wrong'); assert.equal(s.sick, 2);
  assert.equal(Pet.cure(s, 1), 'more'); assert.equal(Pet.cure(s, 1), 'ok'); assert.equal(s.sick, 0);

  // answering every reminder keeps the pet alive; reminders are never at night or pointless
  let worst = 100, count = 0;
  seeds(p => {
    let t = p.born; const at = x => (600 + (x - p.born) / MIN) % 1440;
    while (t < p.born + 10 * 24 * H) {
      const w = Pet.nextAlert(p, t, at(t)); assert(w >= 0, 'no reminder');
      t += w + 15000; const egg = p.stage === 0; Pet.advance(p, t, at(t));
      assert(!p.died); if (egg) { assert.equal(p.stage, 1); continue; }
      assert(!Pet.isNight(at(t - 15000)), 'night reminder'); assert(Pet.needs(p).length, 'pointless reminder');
      worst = Math.min(worst, Pet.health(p)); count++; care(p);
    }
    assert.equal(p.stage, 3);
  });
  console.log('lowest health when answering reminders', Math.round(worst), '| reminders per day', (count / N / 10).toFixed(1));

  // saves from both earlier releases still load, as the same pet they looked like
  const v10 = { v: 1, n: 5, stage: 1, warm: 180000, grow: 50, food: 60, fun: 60, sick: 1, born: T0, last: T0, seed: 9, walk: null };
  const v11 = { ...v10, bad: 100, died: 0, alarm: 3, due: 5, mute: 1 };
  for (const o of [v10, v11]) { assert(!Pet.valid({ ...o })); const u = Pet.upgrade({ ...o }); assert(Pet.valid(u)); assert.equal(u.sp, 0); assert.equal(u.grow, 50); }
  assert.equal(Pet.upgrade({ ...v11 }).bad, 100); assert.equal(Pet.upgrade(null), null);
  { const u = Pet.upgrade({ ...v11, stage: 3, grow: 5200, hi: [9, 0, 0] }); assert(Pet.valid(u)); assert(u.lv >= 20 && u.lv <= 25 && u.form === 2 && u.seen === 2, u.lv + ' ' + u.form); assert.equal(u.df.split('2').length, 4);
    const t = Pet.upgrade({ ...v11, stage: 2, grow: 1500 }); assert(Pet.valid(t) && t.lv >= 10 && t.form === 1); const e = Pet.upgrade({ ...v11, stage: 0, grow: 0 }); assert(Pet.valid(e) && e.lv === 1); }
  // weather: every forecast index maps, risk follows it, and each illness kind stays possible
  for (let i = 0; i < 29; i++) assert(Pet.WEATHER[Pet.weather(i, 30)]);
  assert.equal(Pet.weather(3, 35), 2); assert.equal(Pet.weather(3, 30), 1); assert.equal(Pet.weather(7, 35), 4); assert.equal(Pet.weather(undefined), 0); assert.equal(Pet.weather(99, 1), 0);
  const sickDays = (sp, wx) => { let n = 0; for (let i = 0; i < 1500; i++) { const p = Pet.create(T0 + i * 7919777); Object.assign(p, { stage: 1, sp, wx, food: 100, fun: 100 });
    Pet.advance(p, p.born + 4 * H, 840); n += p.sick > 0; } return n / 1500; };
  const dry = sickDays(1, 1), wet = sickDays(1, 4), frog = sickDays(5, 4); assert(wet > dry * 1.7 && frog < dry, `${dry} ${wet} ${frog}`);
  console.log('ill within 4 h: sunny', dry.toFixed(3), 'rain', wet.toFixed(3), 'rain-loving', frog.toFixed(3));
  // games lift the mood only so far
  const g = Pet.create(T0); assert.equal(Pet.canPlay(g), 'egg'); g.stage = 1; g.fun = 20; assert.equal(Pet.canPlay(g), 'ok');
  assert(Pet.played(g, 1, 10)); assert.equal(g.fun, 35); assert(!Pet.played(g, 1, 9)); for (let i = 0; i < 9; i++) Pet.played(g, 0, 40); assert.equal(g.fun, 70);
  g.fun = 90; Pet.played(g, 0, 40); assert.equal(g.fun, 90); assert.equal(JSON.stringify(g.hi), '[40,10,0]'); g.food = 5; assert.equal(Pet.canPlay(g), 'weak');
  // walking, including the midnight reset
  const w = Pet.create(T0); w.stage = 1; w.fun = 0;
  assert.equal(Pet.toggleWalk(w, 9000), 'ok'); assert(!Pet.stepsNow(w, 9040)); assert.equal(w.walk.done, 40);
  assert(!Pet.stepsNow(w, 30)); assert.equal(w.walk.done, 70);
  assert(Pet.stepsNow(w, 500)); assert.equal(w.walk, null); assert.equal(Math.round(w.fun), 60);
  for (const bad of [null, {}, { ...w, food: NaN }, { ...w, stage: 9 }, { ...w, sp: 99 }, { ...w, taste: '1' }]) assert(!Pet.valid(bad));
}

// --- real page on a mock band ---
const files = {}; let now = T0, stepCount = 5000, hour = 10, minute = 0, widgets, tickFn, opened = 0, buzzes = [], period = 0, busy = null;
let keep = false, keeps = 0;
let lit = 0;                                 // a second bright request is ignored, as on the band
let bleRx = null, bleTx = [];
const ble = { createConnect(f) { assert(!bleRx, 'opened twice'); bleRx = f; }, disConnect() { assert(bleRx); bleRx = null; }, send(b, n) { assert(bleRx); assert.equal(b.byteLength, n); bleTx.push(Buffer.from(b).toString('latin1')); }, connectStatus: () => true };
let more = [], tide = null, weather = null, dirty = 0, gesture = null;
const fds = {};
const hmFS = { O_RDONLY: 0, O_RDWR: 2, O_CREAT: 4, O_TRUNC: 8,
  stat: n => files[n] ? [{ size: files[n].length }, 0] : [null, 2],
  open(n, f) { if (f & 8) files[n] = Buffer.alloc(0); opened++; fds[opened] = n; return opened; },
  read(fd, buf, o, l) { files[fds[fd]].copy(Buffer.from(buf), 0, 0, l); },
  write(fd, buf, o, l) { files[fds[fd]] = Buffer.from(Buffer.from(buf, o, l)); },
  close(fd) { assert(fds[fd]); delete fds[fd]; } };
const same = new Proxy({}, { get: (_, k) => k });
let page, updates = 0, alarms = {}, alarmId = 0, exited = 0, alarmOk = true;
function open() {
  widgets = []; const current = {};
  class D extends Date { static now() { return now; } }
  const ctx = vm.createContext({ Date: D, hmFS, __$$hmAppManager$$__: { currentApp: { current } },
    DeviceRuntimeCore: { Page: o => o }, hmBle: ble,
    hmApp: { exit() { exited++; }, setScreenKeep(on) { keep = on; keeps++; }, registerGestureEvent(f) { gesture = f; }, unregisterGestureEvent() { gesture = null; }, alarmCancel(i) { delete alarms[i]; },
      alarmNew(o) { if (!alarmOk) return -1; assert(o.delay > 0 && Number.isInteger(o.delay)); alarms[++alarmId] = now + o.delay * 1000; return alarmId; } },
    hmSetting: { setBrightScreen(n) { assert(n <= 600, 'long requests restarted the band'); if (!lit) lit = n; }, setBrightScreenCancel() { lit = 0; } },
    timer: { createTimer(a, b, f) { assert(!tickFn, 'two timers'); tickFn = f; period = b; return 1; }, stopTimer() { tickFn = null; } },
    hmSensor: { id: same, event: same, createSensor: id => id === 'TIME' ? { get hour() { return hour; }, get minute() { return minute; } }
      : id === 'STEP' ? { get current() { return stepCount; } } : id === 'WEATHER' ? { current: 26, getForecastWeather() { if (!weather) throw new Error('none'); return { cityName: 'Jakarta', forecastData: { count: 1 + more.length, data: [weather, ...more] }, tideData: tide }; } }
      : { start() { buzzes.push(this.scene); }, stop() {} } },
    hmUI: { text_style: same, data_type: same, widget: same, align: same, prop: same, event: same, setLayerScrolling() {},
      createWidget(type, p) { const w = { type, p: { ...p }, visible: true,
        setProperty(k, v) { updates++; if (k === 'VISIBLE') { this.visible = v; if (!v) dirty = 1; } else { if (this === widgets[0] && v.color !== this.p.color) dirty = 0; Object.assign(this.p, v); } },
        addEventListener(e, f) { this[e === 'CLICK_DOWN' ? 'down' : 'click'] = (...a) => { busy = w; try { f(...a); } finally { busy = null; } }; } }; widgets.push(w); return w; },
      deleteWidget() { assert(false, 'deleted widgets stay on the real screen'); } } });
  let src = fs.readFileSync(dir + 'page/index.js', 'utf8');
  for (let n = 0; n < 2; n++) src = src.replace(/^[ \t]*\/\/ @include (\S+)$/gm, (_, f) => fs.readFileSync(dir + 'page/' + f, 'utf8'));
  vm.runInContext(src, ctx); page = current.module; page.build();
}
// Text as the band draws it: Roboto widths per 1000, rows 1.41 times the size (measured on a photo).
const WIDE = [248, 258, 320, 616, 562, 732, 622, 175, 342, 348, 431, 567, 197, 276, 264, 413, 562, 562, 562, 562, 562, 562, 562, 562, 562, 562, 242, 211, 508, 549, 523, 473, 898, 652, 623, 651, 656, 568, 553, 681, 713, 272, 552, 627, 539, 873, 713, 688, 631, 688, 616, 594, 597, 648, 637, 887, 627, 601, 599, 265, 411, 265, 418, 451, 309, 544, 562, 523, 564, 530, 348, 562, 551, 243, 239, 507, 243, 877, 552, 570, 562, 568, 339, 516, 327, 551, 484, 751, 496, 473, 496, 338, 244, 338, 680];
const long = (t, size) => [...t].reduce((n, c) => n + (WIDE[c.charCodeAt(0) - 32] || 400), 0) * size / 1000;
const rows = p => p.text.split('\n').reduce((n, line) => { let row = ''; n++; for (const w of line.split(' ')) { if (row && long(row + ' ' + w, p.text_size) > p.w) { n++; row = w; } else row = row ? row + ' ' + w : w; } return n; }, 0);
const tight = new Set();
const fits = p => { if (!p.text || /^W+$/.test(p.text)) return; if (p.text_style === 'WRAP') { const h = rows(p) * p.text_size * 1.41; if (h > p.h) tight.add(`${Math.round(h)} high in ${p.h}: ${JSON.stringify(p.text)}`); }
  else if (long(p.text, p.text_size) > p.w) tight.add(`${Math.round(long(p.text, p.text_size))} wide in ${p.w}: ${p.text}`); };
const check = () => { for (const w of widgets) { const { p, type } = w;
  if (!gesture() && w.visible && type !== 'IMG_LEVEL') assert(p.x >= 0 && p.x + p.w <= 192 && p.y >= 0 && p.y + p.h <= 490, JSON.stringify(p));
  if (type === 'IMG') assert(assets.has(p.src), 'missing image ' + p.src);
  if (type === 'FILL_RECT') assert(p.w > 0 && p.h > 0 && p.x >= 0 && p.x + p.w <= 192, JSON.stringify(p));
  if (type === 'TEXT' && w.visible) fits(p);
  if (type === 'TEXT') assert(!/undefined|NaN/.test(p.text) || p.text.startsWith('kini='), p.text); } };
const OLD = /\b(aku|telur|lapar|bosan|makan|obat|jalan|main|atur|keluar|tutup|lepas|ingat|pengingat|cuaca|hujan|cerah|panas|langkah|menunggu|mulai|belok|skor|rekor|nyawa|hari|nggak|sudah|belum|mati|biasa|langka|unik|dewasa|remaja|bayi|ketuk|lagi|nama|navigasi)\b/i;
const run = n => { for (let i = 0; i < n; i++) { now += period; tickFn(); check(); assert(!dirty, 'hidden widget left on the screen'); for (const x of texts()) assert(!OLD.test(x) || /^(Arah|Jalan Raya|Jl\.)/.test(x), 'not English: ' + x); } };
const tap = src => widgets.find(w => w.click && w.visible && w.p.src === src + '.png').click();
const lastBuzz = () => buzzes[buzzes.length - 1];
const press = t => { for (let k = 0; k < 3 && texts().some(x => /Next .\/3/.test(x)) && !texts().some(x => x.startsWith(t)); k++) tap('b_next'); const i = widgets.findIndex((w, j) => (w.p.text || '').startsWith(t) && (w.click || (widgets[j - 1] || {}).click && w.p.y > 290)); assert(i >= 0, t); (widgets[i].click ? widgets[i] : widgets[i - 1]).click(); };
const petW = () => widgets.find(w => w.type === 'IMG' && w.p.w === 128 && w.p.h === 128);
const texts = () => widgets.filter(w => w.type === 'TEXT' && w.visible).map(w => w.p.text);
const saved = () => Object.values(files).map(f => JSON.parse(f)).sort((a, b) => b.n - a.n)[0];
const shot = name => { if (out) fs.writeFileSync(`${out}/${name}.json`, JSON.stringify(widgets.filter(w => w.visible).map(w => ({ type: w.type, ...w.p })))); };
const edit = f => { page.onDestroy(); const s = saved(); f(s); s.n++; files[`pet${s.n % 2}.json`] = Buffer.from(JSON.stringify(s)); open(); run(1); };

const LV = [1, 3, 11, 22];
const fresh = (sp, stage, more) => edit(s => { const form = [0, 0, 1, 2][stage]; Object.assign(s, { sp, stage, form, seen: form, lv: LV[stage], xp: 0, next: 9999, foe: null, boss: 0, moves: stage < 3 ? [0] : [0, sp + 1, 9], told: stage < 3 ? 0 : 127, hurt: 0, sick: 0, food: 60, fun: 60, bad: 0, died: 0, walk: null, name: Pet.SPECIES[sp].names[0] }, more); });
const has = t => assert(texts().some(x => x.includes(t)), t + ' not in ' + texts().join('|'));
const pending = () => Object.values(alarms);

open(); run(3); has('Egg'); tap('b_nasi'); has('Still an egg'); assert.equal(lastBuzz(), 28); shot('01_telur');
for (let i = 0; i < 18; i++) petW().click(); run(1); has('!'); run(12); has('Lv 1');
// every species: hatching, all stages and moods, and its own trick
for (let sp = 0; sp < 8; sp++) for (let stage = 1; stage <= 3; stage++) {
  fresh(sp, stage); run(19); const seen = new Set(); let shown = false;
  const F = sp * 9 + [0, 0, 1, 2][stage];
  for (let i = 0; i < 40; i++) { run(1); widgets.filter(w => w.visible && w.p.src).forEach(w => seen.add(w.p.src)); if (!shown && stage === 3) { shown = true; shot('1' + sp + '_aksi'); } }
  assert(seen.has(`p${F}.png`) && seen.has(`e${F}h.png`) && seen.has(`e${F}b.png`), [...seen].join());
}
// food menu: paging, liked, refused
fresh(7, 2, { taste: '222222222000', food: 40 }); tap('b_nasi'); run(1); has('What to eat?'); shot('20_menu');
press('Next'); has('Next 2/3'); tap('b_burger'); has('Yum, love it!'); assert.equal(lastBuzz(), 24); run(1); shot('21_doyan'); assert(saved().food > 80);
edit(s => { s.food = 40; s.taste = '0'.repeat(12); s.seed = 12345; }); tap('b_nasi'); let no = false;
for (let i = 0; i < 12 && !no; i++) { tap('b_apel'); no = texts().some(t => t.includes('No apple')); } assert(no); assert.equal(lastBuzz(), 28); run(1); shot('22_nolak');
press('Close'); assert(widgets.some(w => w.p.src === 'b_walk.png')); tap('b_nasi'); run(60); assert(widgets.some(w => w.p.src === 'b_walk.png'), 'menu closes itself');
// medicine
fresh(3, 2, { sick: 1, ill: 2 }); has('cold'); tap('b_suntik'); run(1); shot('23_obat'); tap('b_tablet'); has('didn\'t help'); assert.equal(lastBuzz(), 28); assert.equal(saved().sick, 1);
run(9); tap('b_sirup'); has('better'); assert.equal(saved().sick, 0); run(9);
// rename and release need confirmation
let name = saved().name; press(name); assert.equal(saved().name, name); press(name); assert.notEqual(saved().name, name);
const btn_ = t => { const w = widgets.find(w => w.visible && w.type === 'TEXT' && w.p.text === t && w.click); assert(w, t + ' | ' + texts().join('|')); w.click(); run(2); };
tap('b_more'); run(1); shot('27_atur'); press('Release'); press('Release'); run(12); press('Release'); assert.equal(saved().stage, 2, 'slow taps must not release');
press('Release'); press('Release'); run(2); btn_('Hatch'); assert.equal(saved().stage, 0); run(3);
// walking while the app is closed
fresh(6, 2, { fun: 20 }); has('Bored'); tap('b_walk'); run(9); stepCount += 60; run(2); has('60 / 200 steps'); shot('24_jalan');
page.onDestroy(); stepCount += 500; now += 5 * MIN; open(); run(2); assert.equal(saved().walk, null); assert(saved().fun > 60);
hour = 23; fresh(4, 3); run(2); has('Zzz'); shot('25_tidur'); hour = 10;
// torn save falls back to the older slot
page.onDestroy(); files[`pet${saved().n % 2}.json`] = Buffer.from('{"v":1,'); open(); run(1); has('Lv 22'); page.onDestroy(); alarms = {}; open(); run(1);
assert.equal(pending().length, 1, 'exactly one reminder');
// ignored reminder: closes by itself and plans the next one; an answered one stays open
fresh(1, 3, { food: 31, fun: 95, rate: 1, drain: 0.5 }); page.onDestroy(); now = pending()[0]; alarms = {}; exited = 0; open(); run(1); has('I\'m '); run(70);
assert.equal(exited, 1); page.onDestroy(); assert.equal(pending().length, 1); assert(pending()[0] - now > 10 * MIN);
now = pending()[0]; alarms = {}; open(); run(2); tap('b_nasi'); run(90); assert.equal(exited, 1);
tap('b_more'); press('Alert'); run(1); assert.equal(pending().length, 0); has('Alert: off'); tap('b_bell0'); run(1); has('Alert: on'); assert.equal(pending().length, 1);
{ const due = pending()[0]; run(3); page.onDestroy(); assert.equal(pending().length, 1); assert(Math.abs(pending()[0] - due) < 2000, 'leaving moved the reminder');
  now = pending()[0] + 5 * MIN; alarms = {}; open(); run(1); has('Missed'); run(21); edit(s => { s.food = 60; s.sick = 0; }); }
// meters are hidden, hints are not
fresh(3, 2, { food: 45, fun: 60 }); run(9); has('Tummy'); assert(widgets.filter(w => w.type === 'FILL_RECT' && w.visible).length === 1); assert(!texts().some(t => /Full|Fun$|Health$/.test(t)));
// weather in all kinds, day and night
[[3, 30], [3, 35], [0, 30], [7, 28], [15, 28], [8, 0], [13, 20]].forEach(([index, high], i) => { weather = { index, high, low: high - 7 };
  for (const h of [10, 23]) { hour = h; fresh([6, 7, 1, 5, 3, 4, 2][i], 3); assert.equal(saved().wx, i + 1); run(3); { const now_ = widgets.filter(w => w.type === 'IMG_LEVEL' && w.p.w === 192); assert.equal(now_.length, 2); assert(now_[0].visible); for (const w of now_) { assert.equal(w.p.image_array.length, 29); w.p.image_array.forEach(x => { assert(assets.has(x), x); assert.equal(x[2], h === 10 ? 'd' : 'n'); }); assert(w.p.image_array[4].startsWith('w3') && w.p.image_array[7].startsWith('w4')); } const on = new Set(); for (let j = 0; j < 8; j++) { run(1); on.add(now_[1].visible); } assert.equal(on.size, 2, 'the sky moves'); } assert(texts().includes('Forecast'));
    if (i === 4) run(4); shot((h === 10 ? '3' : '4') + i + '_cuaca'); } hour = 10; tap('b_w' + (i + 1)); run(2); has('Now 26°  Jakarta'); has('Today'); has((high - 7) + '/' + high + '°'); has(/monsters/.exec(texts().join()) ? 'monsters' : 'none'); btn_('Close'); run(3); assert.equal(period, 300); });
weather = null; fresh(1, 3); assert.equal(saved().wx, 0); tap('b_w0'); run(2); has('No phone data'); has('monsters'); btn_('Close'); run(3);
{ weather = { index: 5, high: 31, low: 24 }; more = [[0, 32], [3, 34], [15, 29], [25, 30]].map(([index, high]) => ({ index, high, low: high - 7 })); tide = { count: 1, data: [{ sunrise: { hour: 5, minute: 31 }, sunset: { hour: 18, minute: 5 } }] };
  fresh(0, 3); tap('b_w4'); run(2); has('Today\nBasil loves rain!'); has('Sunset 18:05'); { const W = vm.runInNewContext(fs.readFileSync(dir + 'inc/core.js', 'utf8') + fs.readFileSync(dir + 'inc/wild.js', 'utf8') + ';Wild'), day = Math.floor((now - new Date(now).getTimezoneOffset() * 6e4) / 864e5), el = [...W.elements(saved(), false, day)].slice(1); has('More ' + W.ELEM[1 + el.indexOf(Math.max(...el))].toLowerCase() + ' monsters'); } const d = i => ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][new Date(now + i * 864e5).getDay()]; has(d(1) + '\n25/32°'); has(d(2) + '\n27/34°'); shot('w0_ramalan'); btn_('Next'); run(1); has(d(3)); has(d(4)); assert(!texts().some(x => x.startsWith('Today\n2'))); shot('w1_ramalan'); btn_('Next'); run(1); has('Today'); btn_('Close'); run(3);
  fresh(3, 3); tap('b_w4'); run(2); has('Easy to fall ill'); btn_('Close'); run(3); fresh(3, 0); tap('b_w4'); run(2); has('Forecast'); btn_('Close'); run(3); more = []; tide = null; }
{ weather = { index: 5, high: 31, low: 24 }; fresh(3, 2); const n = widgets.length; tap('b_more'); run(1); press('Check'); assert(bleTx.pop().startsWith('\x01\x01\x01\x00\x14\x00\x00\x00' + String.fromCharCode(...[0, 8, 16].map(b => 7834418 >> b & 255)) + '\x00'));
  { const m = Buffer.from('\x01\x00junk PP1|halo~\x00', 'latin1'); bleRx(0, m.buffer.slice(m.byteOffset, m.byteOffset + m.length), m.length); assert(bleTx.pop().includes('PP1|OK halo~')); run(3); has('text=halo'); has('in=1'); } shot('51_cek');
  run(3); widgets[n].click(); run(1); assert(bleTx.pop().includes('PP1|H~'), 'back to asking for songs'); assert(widgets.slice(n).every(w => !w.visible && !w.p.text));
  tap('b_nasi'); press('Close');
  weather = null; tap('b_more'); run(1); press('Check'); run(3); page.onDestroy(); open(); run(1); }
{ // navigation: hello, directions, buzz marks, silence, exit
  const msg = x => { const m = Buffer.from('\x01\x01\x04\x00PP1|' + x + '~', 'latin1'); bleRx(0, m.buffer.slice(m.byteOffset, m.byteOffset + m.length), m.length); };
  fresh(7, 3); tap('b_more'); run(1); shot('70_atur'); bleTx = []; press('Navigate'); assert(gesture()); assert(bleTx.some(b => b.includes('PP1|V~'))); run(1); has('Waiting for Maps'); shot('71_tunggu'); buzzes = [];
  msg('N|L|850|Belok kiri|Jl. Kebon Sirih'); run(1); has('850 m'); has('Turn left'); has('Jl. Kebon Sirih'); assert.deepEqual(buzzes, [28]); shot('72_kiri');
  for (const m of [400, 300, 200, 80, 40]) { msg('N|L|' + m + '|Belok kiri|Jl. Kebon Sirih'); run(1); } assert.deepEqual(buzzes, [28, 0, 9]);
  msg('N|L|1240|Belok kiri|Jl. Kebon Sirih'); run(1); has('1,2 km'); assert.equal(buzzes.length, 4);
  for (const [i, a] of ['S', 'L', 'R', 'SL', 'SR', 'HL', 'HR', 'UL', 'UR', 'O', 'D', 'X'].entries()) { msg(`N|${a}|150|${a === 'R' ? 'Belok kanan' : 'Arah ' + a}|Jalan Raya Pasar Minggu Raya`); run(1); assert(widgets.some(w => w.visible && w.p.src === 'a_' + a + '.png')); shot('73' + String.fromCharCode(97 + i)); }
  msg('N|S|-1|Mulai jalan|Jl. A'); run(1); assert(!texts().some(t => /^-|NaN/.test(t))); bleTx = []; run(60); assert(bleTx.length >= 5); run(30); has('Phone lost?');
  msg('N|S|50|Lurus|Jl. A'); run(1); has('50 m'); msg('I'); run(1); has('Waiting for Maps'); msg('N|broken'); run(1);
  press('Exit'); run(1); assert(bleTx.pop().includes('PP1|H~')); assert(!gesture()); run(2); has('Play'); assert(!texts().includes('Exit')); assert.equal(pending().length, 1);
  tap('b_more'); run(1); press('Navigate'); run(2); has('Exit'); page.onDestroy(); assert(!bleRx); open(); run(1); press('Exit'); run(1);
  fresh(0, 0); tap('b_more'); run(1); press('Navigate'); run(3); press('Exit'); run(2); }
{ // navigation survives the screen going off, a reminder, and ends by itself
  const msg = x => { const m = Buffer.from('PP1|' + x + '~', 'latin1'); bleRx(0, m.buffer.slice(m.byteOffset, m.byteOffset + m.length), m.length); };
  fresh(7, 3, { kept: 0 }); keep = false; tap('b_more'); run(1); press('Navigate'); run(1); msg('N|R|500|Belok kanan|Jl. A'); run(2); assert(lit === 600);
  { assert.equal(keep, false, 'tried only when all else is fine'); run(18); assert.equal(saved().risk, 4); assert.equal(keep, true); run(20); assert.equal(saved().risk, 0); assert.equal(saved().kept, 1); lit = 0; run(70); assert.equal(lit, 600, 'renewed'); press('Exit'); run(2); assert.equal(keep, false);
    tap('b_more'); run(1); press('Navigate'); run(1); assert.equal(keep, true, 'at once when known to be safe'); press('Exit'); run(2);
    edit(s => { s.kept = 0; }); tap('b_more'); run(1); press('Navigate'); run(22); assert.equal(saved().risk, 4); tickFn = null; bleRx = null; gesture = null; alarms = {}; keep = false; open(); run(1); has('Navigation stopped'); assert.equal(saved().crash, 4); tap('b_more'); run(1); press('Navigate'); run(60); assert.equal(keep, false, 'never again'); assert.equal(saved().risk, 0); press('Exit'); run(2); edit(s => { s.crash = 0; }); tap('b_more'); run(1); press('Navigate'); run(1); msg('N|R|500|Belok kanan|Jl. A'); run(2); }
  lit = 0; now += 8000; run(1); assert(lit === 600, 'lit again after a pause'); const left = exited;
  page.onDestroy(); now += 12 * MIN; open(); assert(widgets.some(w => w.visible && w.p.text === 'Exit')); assert(lit === 600);
  msg('N|R|80|Belok kanan|Jl. A'); run(80); has('Exit'); msg('N|R|70|Belok kanan|Jl. A'); run(1); has('70 m'); assert.equal(exited, left);
  page.onDestroy(); now += 5 * MIN; open(); run(100); has('Play'); assert(lit === 60);          // arrived meanwhile: phone is quiet
  page.onDestroy(); open(); run(1); has('Play');
  tap('b_more'); run(1); press('Navigate'); msg('I'); run(1100); has('Play'); 
  press('More');
  // the band restarts while opening: the save tells, and nothing opens by itself again
  press('Navigate'); run(3); assert.equal(saved().risk, 3); tickFn = null; bleRx = null; gesture = null; alarms = {}; open(); run(1); has('Navigation stopped'); assert(!texts().includes('Exit')); msg('N|L|5|a|b'); run(2); assert(!texts().includes('Exit')); assert.equal(saved().crash, 3); assert.equal(saved().nav, 0);
  tap('b_more'); run(1); press('Navigate'); run(30); has('Exit'); assert.equal(saved().risk, 0); press('Exit'); run(2);
  page.onDestroy(); { const s = saved(); s.risk = 2; s.n++; files[`pet${s.n % 2}.json`] = Buffer.from(JSON.stringify(s)); } open(); run(1); tap('b_more'); run(1); press('Navigate'); run(3); assert.equal(lit, 60, 'the step that failed is left out'); press('Exit'); run(2); edit(s => { s.crash = 0; }); run(20); }
{ // songs: asked for from the home page, title in pieces, dance, pause, silence
  const msg = x => { const m = Buffer.from('\x01\x01\x04\x00PP1|' + x + '~', 'utf8'); bleRx(0, m.buffer.slice(m.byteOffset, m.byteOffset + m.length), m.length); };
  const srcs = n => { const r = new Set(); for (let i = 0; i < n; i++) { run(1); widgets.filter(w => w.visible && w.p.src).forEach(w => r.add(w.p.src)); } return r; };
  const seen = n => { const r = new Set(); for (let i = 0; i < n; i++) { run(1); texts().forEach(t => r.add(t)); } return r; };
  bleTx = []; fresh(3, 2); assert(bleTx.some(b => b.includes('PP1|H~'))); bleTx = []; run(60); assert.equal(bleTx.filter(b => b.includes('PP1|H~')).length, 2);
  msg('M|1|Sampai Jadi Debu Versi Panjang Sekali|Banda Neira'); const t = seen(40); for (const x of ['Sampai Jadi Debu', 'Versi Panjang', 'Sekali', 'Banda Neira']) assert(t.has(x), [...t].join());
  const d = srcs(32); assert(d.has('note.png')); assert(d.has('e28h.png')); assert(d.has('p28.png')); shot('80_joget'); msg('M|1|x|y'); run(3); shot('81_joget');
  msg('M|1|夜に駆ける café|'); assert(seen(8).has('夜に駆ける café')); msg('M|1|' + 'W'.repeat(36) + '|'); run(1); assert(texts().every(x => x.length < 40));
  msg('M|1|'); run(1); assert(!srcs(8).has('note.png')); msg('N|L|5|a|b'); assert(lit === 600, 'opens by itself'); run(1); has('5 m'); press('Exit'); run(2); assert(lit === 60); msg('N|L|5|a|b'); run(1); has('Play'); msg('M|1|A|B'); assert(srcs(3).has('note.png')); msg('M|0'); assert(!srcs(8).has('note.png'));
  msg('M|1|A|B'); run(130); assert(!srcs(8).has('note.png'), 'silent phone'); msg('M|1|A|B'); tap('b_more'); run(1); assert(texts().includes('Navigate')); press('Navigate'); run(2); press('Exit'); run(2);
  fresh(0, 0); msg('M|1|A|B'); assert(seen(40).has('A')); page.onDestroy(); assert(!bleRx); open(); run(1); }
{ // the phone app: gets the pet and the album, gives the weather, changes nothing else
  const msg = x => { const m = Buffer.from('\x01\x01\x04\x00PP1|' + x + '~', 'latin1'); bleRx(0, m.buffer.slice(m.byteOffset, m.byteOffset + m.length), m.length); };
  const sent = k => bleTx.map(b => Buffer.from(b).toString('latin1')).filter(b => b.includes('PP1|' + k + '|')).map(b => b.slice(b.indexOf('PP1|') + 4, b.lastIndexOf('~')).split('|'));
  const sky = () => widgets.filter(w => w.visible && /^w\d/.test(w.p.src || '')).map(w => w.p.src[1]);
  bleTx = []; fresh(3, 2); run(100); assert.equal(sent('P').length + sent('B').length, 0, 'silent without the phone app');
  const before = saved(); msg('W|0'); run(12);
  { const p = sent('P')[0], s = saved(); assert.equal(p.length, 25); assert.deepEqual([p[1], p[2], +p[3], +p[4], +p[5], p[6], +p[7]], ['2.7.0', 'home', s.stage, s.sp, s.form, s.name, s.lv]); assert.equal(+p[9], Pet.xpFor(s.lv));
    const b = sent('B')[0]; assert.equal(b[1], s.dw); assert.equal(b[2], s.df); assert.equal(sent('L').length, Math.max(1, s.hall.length)); assert.equal(+sent('L')[0][2], s.hall.length); }
  assert(bleTx.every(b => b.length < 230), 'each message fits one packet'); assert.equal(saved().sky, null);
  bleTx = []; run(60); msg('W|0'); assert(sent('P').length >= 2 && sent('P').length < 14, 'heartbeat ' + sent('P').length); assert.equal(sent('B').length, 0);
  bleTx = []; tap('b_nasi'); run(1); tap('b_apel'); run(5); assert(sent('P').some(p => ['eat', 'yum', 'refuse'].includes(p[13]) && p[14] === 'apel'), 'shows what it eats'); run(40);
  // weather of the phone: sky, words, forecast, and back
  msg('W|4|27|32|10|Mapleton|17:53|5,32,24;4,31,23;3,30,24;1,34,25'); run(2); assert(sky().includes('4') && !sky().some(k => k !== '4'), sky().join()); assert.equal(saved().wx, 4); assert.equal(saved().sky.c, 'Mapleton');
  { const words = new Set(); for (let i = 0; i < 45; i++) { run(1); texts().forEach(x => words.add(x)); } assert(['It\'s raining!', 'Rain today, yay!'].some(x => words.has(x)), [...words].join()); }
  press('Forecast'); run(3); has('Mapleton'); has('27°'); has('24/32°'); has('Sunset 17:53'); shot('90_ramalan'); press('Next'); run(2); has('25/34°'); assert(widgets.some(w => w.visible && w.p.src === 'b_w2.png'), 'hot day'); press('Close'); run(3);
  { const n = saved().n; msg('W|4|27|32|10|Mapleton|17:53|5,32,24;4,31,23;3,30,24;1,34,25'); run(1); assert.equal(saved().n, n, 'the same weather is not saved again'); }
  page.onDestroy(); open(); run(1); assert(sky().includes('4'), 'known at once next time');
  for (const bad of ['W|9|1|1|1|a|b|', 'W|4', 'W|x|1|2|3|a|b|c']) { msg(bad); run(1); assert(Pet.valid(saved())); assert.equal(saved().sky, null); }
  msg('W|5|27|32|0|A|17:53|'); run(1); assert.equal(saved().wx, 5); page.onDestroy(); now += 4 * H; open(); run(1); assert.notEqual(saved().wx, 5, 'old weather is dropped');
  // directions stay while weather arrives; a walk, a game and the end are reported
  msg('W|0'); run(3); bleTx = []; tap('b_more'); run(1); press('Navigate'); run(1); assert(sent('P').some(p => p[2] === 'nav')); msg('N|L|850|Belok kiri|Jl. A'); msg('W|4|27|32|10|K|17:53|'); run(1); has('850 m'); press('Exit'); run(6); assert.equal(sent('P').pop()[2], 'home');
  bleTx = []; page.onDestroy(); assert.equal(sent('P').pop()[2], 'bye'); open(); run(2);
  edit(s => { s.hall = [0, 1, 2].map(i => ({ n: 'Basil' + i, f: 10 + i, l: 20, h: 70, w: 3, by: '-' })); }); bleTx = []; msg('W|0'); run(16); assert.deepEqual(sent('L').map(l => l[3]), ['Basil0', 'Basil1', 'Basil2']);
  // nothing the phone says can touch the pet
  const care = s => JSON.stringify([s.food, s.fun, s.lv, s.xp, s.name, s.form, s.dw, s.df, s.wins]), was = care(saved());
  for (const x of ['P|2.7.0|home|3|7|8|Hack|50', 'B|' + '2'.repeat(64) + '|' + '2'.repeat(80), 'L|0|1|x|1|1|1|1|', 'F|1', 'K|1']) msg(x); page.onDestroy(); assert.equal(care(saved()), was); open(); run(1); }
// games: bots play each one on the real page, then exit, replay and records
for (let k = 0; k < 3; k++) {
  fresh([7, 1, 3][k], [3, 2, 3][k], { food: 60, fun: 40 }); const count = widgets.length; tap('b_play'); run(1); if (!k) shot('60_menu'); tap(['b_fly', 'b_run', 'b_catch'][k]); assert.equal(widgets.filter(w => w.p.text === 'Exit').length, 1);
  assert.equal(period, 40); assert(gesture()); assert(!pending().length || pending()[0] - now >= 600000);
  const sky = widgets.find(w => w.type === 'FILL_RECT' && w.down), hit = () => sky.down(); let n = 0; run(20); shot('6' + (k + 1) + 'a_mulai'); hit(); updates = 0;
  const hero = () => widgets.find(w => w.type === 'IMG' && w.p.w === 64).p;
  for (; n < 4000 && !texts().some(t => /NEW RECORD|over/.test(t)); n++) { run(1);
    if (k === 0 && hero().y > 250 && n < 400) hit(); if (k === 1 && n < 400 && widgets.some(w => w.visible && /cactus/.test(w.p.src) && w.p.x < 95)) hit(); if (k === 2 && n % 37 === 0) hit();
    if (n === [70, 60, 90][k]) shot('6' + (k + 1) + 'b_main'); }
  assert(n < 4000, 'never ends'); shot('6' + (k + 1) + 'c_selesai'); assert(updates / n < 14, 'redraws ' + updates / n); console.log('game', k, 'frames', n, 'redraws per frame', (updates / n).toFixed(1), 'record', saved().hi[k]);
  hit(); run(1); assert(texts().some(t => /RECORD|over/.test(t)), 'stray tap must not restart'); run(20); hit(); run(5); press('Exit'); run(1);
  assert(!widgets.some(w => w.visible && (w.down || w.p.text === 'Exit')), 'game left on screen'); assert(widgets.filter(w => w.down).every(w => !w.p.text)); assert.equal(period, 300); assert(!gesture()); run(3); has('b_' && 'Play'); assert.equal(pending().length, 1);
}
{ const n = widgets.length; for (let i = 0; i < 6; i++) { tap('b_play'); tap(['b_fly', 'b_run', 'b_catch'][i % 3]); run(4); press('Exit'); run(1); } assert(widgets.length - n <= 17, 'overlay is made once'); }
tap('b_play'); tap('b_fly'); run(3); page.onDestroy(); assert.equal(tickFn, null); open(); run(3);
fresh(2, 2, { sick: 1 }); tap('b_play'); has('Needs medicine'); run(9);
{ // battles, album, boss, evolution, and what a lost fight costs
  const all = () => widgets.filter(w => w.visible && w.p.src).map(w => w.p.src), until = (f, what, max = 700) => { let i = 0; while (!f()) { assert(i++ < max, 'never: ' + what + ' | ' + texts().join('|')); run(1); } return i; };
  const btn = t => { const i = widgets.findIndex(w => w.visible && w.type === 'TEXT' && w.p.text === t && w.click); assert(i >= 0, t + ' | ' + texts().join('|')); widgets[i].click(); run(1); };
  const canPick = () => texts().includes('Run') && widgets.some(w => w.visible && w.p.text === 'Run'), home = () => period === 300;
  const foe = { r: 0, o: -1, t: 0, h: 100, a: 100, boss: 0, b: 0, e: 3, l: 9 };
  // a walk meets monsters by itself; the menu has no battle
  fresh(0, 2, { food: 80 }); tap('b_play'); run(1); shot('a0_play'); assert(!texts().some(x => /Battle|Boss/.test(x))); press('Close'); edit(s => { s.next = 30; }); stepCount += 100; run(3); assert.equal(period, 300, 'no walk, no monster');
  tap('b_walk'); run(9); stepCount += 29; run(1); assert.equal(period, 300); stepCount += 2; run(1); assert.equal(period, 60); until(() => texts().includes('Fight'), 'meet'); assert(saved().foe); assert(saved().next >= 40); btn('Run'); until(home, 'ran'); assert.equal(saved().foe, null); assert(saved().walk, 'the walk goes on');
  edit(s => { s.next = 30; }); page.onDestroy(); stepCount += 60; open(); assert.equal(period, 60, 'met while the app was closed'); until(() => texts().includes('Fight'), 'meet'); now += 121000; until(home, 'wandered off'); assert.equal(saved().foe, null);
  fresh(0, 2, { food: 80, fun: 60, foe: { ...foe } }); const n0 = widgets.length;
  assert.equal(period, 60); until(() => texts().includes('Fight'), 'meet'); has('Globino'); has('dies'); has('Danger: Easy'); shot('a1_meet'); assert(gesture());
  btn('Fight'); until(canPick, 'menu'); has('Bump'); has('Level 12'); has('Level 16'); shot('a2_menu'); updates = 0; let frames = 0, big = 0, wins = 0;
  btn('???'); assert(canPick(), 'locked skills do nothing');
  while (!home()) { if (canPick()) btn('Bump'); const u = updates; run(1); big = Math.max(big, updates - u); frames++; if ([20, 26, 60].includes(frames)) shot('a3_hit' + frames); assert(frames < 3000); }
  console.log('battle frames', frames, 'redraws per frame', (updates / frames).toFixed(1), 'most', big); assert.equal(saved().wins, 1); assert.equal(saved().dw[3], '2'); assert.equal(saved().foe, null); assert(saved().xp > 0 || saved().lv > 11); assert.equal(widgets.filter(w => w.visible && (w.p.text === 'Fight' || w.p.text === 'Run')).length, 0);
  // elements, new skill on reaching level 12
  fresh(0, 2, { lv: 11, xp: 28, food: 80, fun: 60, foe: { ...foe, l: 6 } }); until(() => texts().includes('Fight'), 'meet'); btn('Fight'); let seen = new Set();
  until(() => { texts().forEach(x => seen.add(x)); if (texts().some(x => x.includes('learned'))) shot('e0_learn'); if (canPick()) btn('Bump'); return home(); }, 'win', 2500); assert([...seen].some(x => x.includes('Basil learned Leaf Lash')), 'learns right after'); assert.deepEqual(saved().moves, [0, 1]); run(20); assert(home()); assert.equal(saved().lv, 12);
  fresh(5, 3, { lv: 25, food: 80, fun: 60, foe: { r: 4, o: -1, t: 3, h: 115, a: 100, boss: 0, f: 45 + 6, l: 25 } }); until(() => texts().includes('Fight'), 'meet'); has('Magmaro'); has('Legendary'); shot('a4_rare'); btn('Fight'); until(canPick, 'menu'); shot('a5_skills');
  btn('Star Dance'); run(2); seen = new Set(); let k = 0; until(() => { all().forEach(x => seen.add(x)); if (++k === 24) shot('a6_star'); return canPick() || home(); }, 'round'); assert(seen.has('fx6.png')); 
  if (!home()) { btn('Bubble Pop'); run(2); k = 0; until(() => { texts().forEach(x => seen.add(x)); if (++k === 24) shot('a6_bubble'); return canPick() || home(); }, 'round'); } if (!home()) { btn('Run'); until(home, 'ran away'); assert.equal(saved().foe, null); assert.equal(saved().died, 0); }
  // full: pick what to forget, change your mind, skip for good, only once
  fresh(0, 3, { lv: 25, told: 7 }); assert.equal(period, 60); until(() => texts().includes('Skip'), 'offer'); has('Learn Cheer Up?'); has('Heals'); shot('e1_offer'); btn('Leaf Lash'); run(1); has('Forget Leaf Lash for good'); shot('e2_sure'); btn('No'); run(1); has('Learn Cheer Up?'); assert.deepEqual(saved().moves, [0, 1, 9]);
  btn('Leaf Lash'); run(1); btn('Yes'); run(1); has('learned Cheer Up'); assert.deepEqual(saved().moves, [0, 24, 9]); until(home, 'done'); run(20); assert(home());
  fresh(0, 3, { lv: 25, told: 7 }); until(() => texts().includes('Skip'), 'offer'); btn('Skip'); run(1); btn('Yes'); until(home, 'skipped'); assert.deepEqual(saved().moves, [0, 1, 9]); assert.equal(saved().told, 15); page.onDestroy(); open(); run(5); assert(home(), 'skipped for good');
  fresh(3, 3, { lv: 25, told: 7, moves: [19, 18, 9], form: 3, seen: 3 }); until(() => texts().includes('Skip'), 'offer'); has('Learn Iron Guard?'); has('only attack'); btn('Star Dance'); has('Learn Iron Guard?'); now += 121000; until(home, 'nobody there'); run(40); assert(home(), 'does not nag'); assert.equal(saved().told, 7); page.onDestroy(); open(); run(1); assert.equal(period, 60);
  // skills that do not hit
  fresh(0, 3, { lv: 25, told: 15, moves: [0, 24, 17], hurt: 50, foe: { ...foe, l: 22 } }); until(() => texts().includes('Fight'), 'meet'); btn('Fight'); until(canPick, 'menu'); has('2 left'); shot('e3_uses');
  for (const [m, say_] of [['Cheer Up', 'feels better'], ['Dust Wing', 'see well']]) { btn(m); run(2); seen = new Set(); k = 0; until(() => { texts().forEach(x => seen.add(x)); if (++k === 24) shot('e4_' + m.slice(0, 5)); return canPick() || home(); }, m); assert([...seen].some(x => x.includes(say_)), [...seen].join('|')); }
  if (!home()) { has('0 left'); btn('Dust Wing'); assert(canPick(), 'used up'); btn('Run'); until(home, 'ran'); }
  // leaving in the middle is no trick: wounds stay, and so does the monster
  fresh(0, 2, { food: 80, hurt: 40, foe: { ...foe, l: 11 } }); until(() => texts().includes('Fight'), 'meet'); btn('Fight'); until(canPick, 'menu'); btn('Bump'); run(3); const w = saved().hurt; page.onDestroy(); assert.equal(tickFn, null); open(); run(2); if (!saved().died) { assert(saved().foe); assert.equal(period, 60); assert(saved().hurt >= w - 1); }
  // weekly boss
  fresh(0, 3, { boss: 1, next: 5 }); run(28); tap('b_walk'); run(1); stepCount += 6; run(1); until(() => texts().includes('Fight'), 'boss'); has('WEEKLY BOSS'); shot('a7_boss'); btn('Run'); until(home, 'later'); assert.equal(saved().boss, 1);
  // the sheets under More: status, quests, past pets, eggs, about
  const sheet = (menu, title) => { tap('b_more'); run(1); press(menu); run(2); assert.equal(period, 60); has(title); }, close = () => { btn('Close'); until(home, 'closed'); };
  assert.equal(JSON.parse(fs.readFileSync(dir + 'app.json')).app.version.name, /VERSION = '([^']+)'/.exec(fs.readFileSync(dir + 'page/index.js', 'utf8'))[1]);
  fresh(0, 3, { lv: 22, xp: 7, hurt: 30, wins: 1, eggs: [3, 7, 5, 0], hall: [{ n: 'Mochi', f: 27, l: 9, h: 30, w: 2, by: 'Rocolith' }, { n: 'Axo', f: 47, l: 24, h: 5, w: 1, by: '-' }], next: 9999 });
  sheet('Status', 'Florabel Lv 22'); has('XP 7 / 47'); has('HP 7'); has('1 win'); shot('f0_status'); btn('Skills'); run(1); has('Leaf Lash (leaf)'); has('Never misses'); shot('f1_skills'); btn('Back'); run(1); has('Florabel'); close();
  sheet('Quests', 'New ones every day'); shot('f2_quests'); assert.equal(saved().task.list.length, 3); close();
  sheet('Hall', '1 / 2'); has('Axo'); has('Died of neglect'); has('Lived 5 h'); btn('Next'); run(1); has('Mochi'); has('Lived 1 d'); has('Fell to Rocolith'); shot('f3_hall'); close();
  sheet('About', 'Version 2.7.0'); has('kriptonhaz'); shot('f4_about'); close();
  sheet('Eggs', '4 / 8 in the bag'); has('Surprise egg'); const cells = () => widgets.filter(w => w.visible && w.p.w === 64 && w.p.h === 64 && w.type === 'IMG'); assert.equal(cells().length, 5); cells()[2].click(); run(1); has('Legendary egg'); shot('f5_eggs'); close(); assert.equal(saved().pick, 2);
  // quests: progress from the page itself, reward, message
  edit(s => { s.task = { day: s.task.day, list: [{ k: 'steps', n: 100, e: 0, p: 90, d: 0 }, { k: 'love', n: 1, e: 0, p: 0, d: 0 }, { k: 'win', n: 2, e: 0, p: 0, d: 0 }], egg: 0, say: '' }; s.taste = '222222222222'; s.food = 40; s.xp = 0; });
  stepCount += 20; run(2); has('Quest done! +32 XP'); assert.equal(saved().xp, 32); run(20); tap('b_nasi'); run(1); tap('b_apel'); run(9); assert.equal(saved().task.list[1].d, 1); until(() => texts().some(x => x.includes('Quest done')), 'told', 60); run(20); press('Close') ;
  // release: the marked egg is next, nothing is inherited from a living pet
  tap('b_more'); run(1); press('Release'); press('Release'); press('Release'); run(2); has('Next egg'); has('Legendary egg'); btn('Cancel'); until(home, 'kept'); assert.equal(saved().stage, 3); run(9);
  tap('b_more'); run(1); press('Release'); press('Release'); press('Release'); run(2); btn('Hatch'); until(home, 'hatched'); { const n = saved(); assert.equal(n.stage, 0); assert.equal(n.sp, 7); assert.deepEqual(n.eggs, [3, 5, 0]); assert.deepEqual(n.moves, [0]); assert.equal(n.hall.length, 3); assert.equal(n.hall[2].by, ''); assert.equal(n.hall[2].l, 23 - (n.hall[2].l === 22)); assert.equal(n.pick, 0); }
  // a night pet on screen: asleep at noon, woken by food, awake in the evening; the egg says which it will be
  fresh(3, 3, { night: 1, form: 9, seen: 9, food: 60, fun: 60, taste: '222222222222' }); has('Hexamew'); has('Zzz'); shot('n0_nap'); tap('b_nasi'); run(1); tap('b_apel'); run(1); has('Yawn'); assert(saved().woke > now); run(14); assert(!texts().includes('Zzz...')); press('Close'); sheet('Status', 'Hexamew'); has('Night pet'); has('Dark type'); shot('n1_status'); close();
  hour = 20; fresh(6, 3, { night: 1, form: 9, seen: 1, food: 60, fun: 60 }); assert.equal(period, 60); until(home, 'evolved'); run(20); assert(all().includes('p78.png')); assert(all().some(x => /^w\dn/.test(x)), 'dark sky'); assert(!texts().includes('Zzz...')); shot('n2_evening');
  tap('b_more'); run(1); press('Release'); press('Release'); press('Release'); run(2); has('Born now: night pet'); btn('Hatch'); until(home, 'egg'); has('Night pet'); shot('n3_egg'); hour = 10; run(1); has('Day pet');
  // a fallen pet passes on a skill
  fresh(0, 3, { eggs: [6], died: now, slain: 'Rocolith', moves: [0, 24, 9], food: 0 }); has('Fell to'); tap('b_more'); run(1); press('New egg'); press('New egg'); press('New egg'); run(2); has('Surprise egg'); shot('f6_choose'); btn('Hatch'); run(1); has('Legacy'); shot('f7_legacy'); btn('Cheer Up'); until(home, 'reborn'); { const n = saved(); assert.deepEqual(n.moves, [0, 24]); assert.deepEqual(n.eggs, [6]); assert.equal(n.died, 0); assert.equal(n.hall.at(-1).by, 'Rocolith'); } has('Egg');
  sheet('Status', 'Egg'); has('Not hatched yet'); close(); sheet('Eggs', '1 / 8'); close();
  // a boss always leaves an egg
  fresh(0, 3, { lv: 50, eggs: [], told: 127, foe: { ...foe, boss: 1, l: 5 } }); until(() => texts().includes('Fight'), 'boss'); btn('Fight'); run(3); seen = new Set();
  until(() => { texts().forEach(x => seen.add(x)); if (canPick() && !texts().includes('Fight')) btn('Leaf Lash'); return home(); }, 'boss fight', 4000); assert.equal(saved().boss, 2); assert.equal(saved().eggs.length, 1); assert([...seen].some(x => /Found an? .* egg!/.test(x)));
  // album, all sixteen pages
  tap('b_play'); assert(!all().includes('b_book.png')); press('Close'); tap('b_more'); run(1); press('Album'); run(2); has('Sprout'); shot('b0_album'); widgets.filter(w => w.visible && w.p.w === 64 && w.p.h === 64)[8].click(); has('???'); assert(!texts().some(x => /Level|Play a|neglect|wins|Tap/.test(x)), 'no hints');
  for (let i = 0; i < 17; i++) { btn('Next'); run(1); if (i === 7) { has('Night'); shot('b2_night'); } if (i === 8) shot('b1_wild'); } has('Sprout'); btn('Close'); until(home, 'closed');
  // evolution is watched, once
  fresh(0, 3, { form: 5, seen: 1 }); assert.equal(period, 60); seen = new Set(); k = 0; until(() => { all().concat(texts()).forEach(x => seen.add(x)); if ([8, 30, 70, 108, 130].includes(++k)) shot('c' + k + '_evo'); return home(); }, 'evolved'); for (const x of ['p1.png', 'x1.png', 'x5.png', 'p5.png', 'Nymphea!']) assert(seen.has(x), x); assert.equal(saved().seen, 5); run(20); assert.equal(period, 300);
  // a lost battle: gone for good, a new egg, but the album stays
  const book = saved().dw; fresh(3, 1, { lv: 2, food: 80, foe: { ...foe, l: 30, b: 4, e: 4 } }); until(() => texts().includes('Fight'), 'meet'); has('DEADLY'); btn('Fight'); until(canPick, 'menu'); btn('Bump'); k = 0;
  until(() => { if (canPick()) btn('Bump'); if (all().includes('grave.png') && !k++) { run(3); shot('d0_lost'); } return home(); }, 'lost'); assert(saved().died); run(2); has('Fell to Rocolith'); shot('d1_grave'); assert.equal(pending().length, 0); page.onDestroy(); open(); run(1); has('Fell to'); tap('b_play'); has('gone'); run(16);
  tap('b_more'); run(1); press('New egg'); press('New egg'); press('New egg'); run(2); btn('Hatch'); until(home, 'new life'); has('Egg'); assert.equal(saved().lv, 1); assert.equal(saved().stage, 0); assert.equal(saved().dw[3], '2'); assert.equal(saved().dw, book.slice(0, 36) + saved().dw[36] + book.slice(37)); assert(saved().df.includes('2')); assert.equal(saved().slain, '');
  const made = widgets.length; for (let i = 0; i < 4; i++) { fresh(1, 1, { foe: { ...foe } }); } until(() => texts().includes('Fight'), 'meet'); const m1 = widgets.length; btn('Run'); until(home, 'x'); tap('b_more'); run(1); press('Album'); run(2); btn('Close'); until(home, 'x'); assert.equal(widgets.length, m1, 'arena is made once'); }
// death and a new egg
fresh(5, 3, { food: 0, bad: 1000 }); has('Help me'); page.onDestroy(); now += 40 * H; open(); run(1); has('gone'); assert.equal(pending().length, 0); shot('26_mati');
tap('b_more'); run(1); press('New egg'); press('New egg'); assert(saved().died); press('New egg'); run(2); btn_('Hatch'); btn_('None'); run(4); assert.equal(saved().died, 0); run(1); has('Egg'); assert.equal(pending().length, 1);
fresh(7, 3); updates = 0; run(200); assert(updates / 200 < 6, 'too many redraws ' + updates / 200);
assert.equal(Object.keys(fds).length, 0);
const big = pt => { const t0 = process.hrtime.bigint(); for (let i = 0; i < 200; i++) Pet.nextAlert(saved(), now, 600); return Number(process.hrtime.bigint() - t0) / 2e8; };
console.log('pet ok, redraws per frame', updates / 200, '| planning ms on Mac', big().toFixed(3));
assert(!tight.size, 'text cut off on the band:\n' + [...tight].join('\n'));
