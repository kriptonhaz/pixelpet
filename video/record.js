// Plays the real app code on the mock band of the tests and writes down every screen.
// node video/record.js <out dir>   ->   one JSON file per clip: [{t, w: [widgets]}]
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.join(__dirname, '..'), out = path.resolve(process.argv[2]);
let src = fs.readFileSync(root + '/tests/test_pet.js', 'utf8');
const cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b); if (i < 0 || j < i) throw new Error(a); src = src.slice(0, i) + src.slice(j); };
cut('// --- rules ---', '// --- real page on');
src = src.slice(0, src.indexOf("open(); run(3); has('Egg')"));
src = src.replace('tickFn(); check();', 'tickFn(); check(); snap();').replace("const root = __dirname + '/../'", "const root = ROOT + '/'");
fs.mkdirSync(out, { recursive: true });
const scenes = `
let film = null, t0 = 0;
function snap() { if (film) film.push({ t: now - t0, sky: weather ? weather.index : -1, w: widgets.filter(w => w.visible).map(w => ({ ...w.p, type: w.type })) }); }
const clip = (name, f) => { film = []; t0 = now; snap(); f(); const last = film[film.length - 1].t; fs.writeFileSync(OUT + '/' + name + '.json', JSON.stringify(film)); console.log(name, film.length, 'frames', (last / 1000).toFixed(1) + ' s'); film = null; };
const srcs = () => widgets.filter(w => w.visible && w.p.src).map(w => w.p.src);
const until = (f, what, max = 2500) => { let i = 0; while (!f()) { if (i++ > max) throw new Error('never: ' + what + ' | ' + texts().join('|')); run(1); } };
const btn = t => { const w = widgets.find(w => w.visible && w.type === 'TEXT' && w.p.text === t && w.click); if (!w) throw new Error(t + ' | ' + texts().join('|')); w.click(); };
const home = () => period === 300, menu = () => texts().includes('Run') && !texts().includes('Fight');
const rain = { index: 5, high: 31, low: 24 };
open(); run(3);
clip('hatch', () => { run(2); for (let i = 0; i < 6; i++) { for (let k = 0; k < 3; k++) petW().click(); run(1); } run(14); });
fresh(5, 1, { food: 40, fun: 50, taste: '222222222222' });
clip('feed', () => { run(3); tap('b_nasi'); run(4); tap('b_apel'); run(10); });
fresh(3, 2, { sick: 1, ill: 0, food: 80 });
clip('meds', () => { run(5); tap('b_suntik'); run(4); tap('b_suntik'); run(10); });
const hero = () => widgets.find(w => w.type === 'IMG' && w.p.w === 64).p;
for (let k = 0; k < 3; k++) { fresh([7, 1, 3][k], [3, 2, 3][k], { food: 60, fun: 40 }); tap('b_play'); run(1); tap(['b_fly', 'b_run', 'b_catch'][k]); run(20);
  const sky = widgets.find(w => w.type === 'FILL_RECT' && w.down); let last = 0;
  clip(['fly', 'jump', 'catch'][k], () => { sky.down(); for (let n = 0; n < 170; n++) { run(1); if (/RECORD|over/.test(texts().join())) break;
    if (k === 0) { const pipes = widgets.filter(w => w.visible && w.type === 'FILL_RECT' && w.p.w > 20 && w.p.w < 60 && w.p.x + w.p.w > 20 && w.p.x < 150).sort((a, b) => a.p.x - b.p.x); const top = pipes.find(w => w.p.y < 5); const goal = top ? top.p.y + top.p.h + 62 : 210; if (hero().y > goal - 6) sky.down(); }
    if (k === 1 && widgets.some(w => w.visible && /cactus/.test(w.p.src) && w.p.x < 92 && w.p.x > 30)) sky.down();
    if (k === 2) { const x = hero().x, food = widgets.filter(w => w.visible && w.type === 'IMG' && w.p.w === 50 && w.p.y < 400 && !/bomb/.test(w.p.src)).sort((a, b) => b.p.y - a.p.y)[0];
      if (food && x !== last && Math.sign(food.p.x - 7 - x) === -Math.sign(x - last) && Math.abs(food.p.x - 7 - x) > 12) sky.down(); last = x; } } }); press('Exit'); run(3); }
// a walk, a monster, the fight, and the level that makes the pet evolve: one take
const fit = { food: 90, fun: 90, lv: 19, xp: 27, moves: [0, 1, 16], told: 3, joy: 0 };
fresh(0, 2, Object.assign({ seed: SEED }, fit, { next: 30 }));
clip('battle', () => { run(4); tap('b_walk'); for (let i = 0; i < 5; i++) { run(2); stepCount += 5; } run(1); stepCount += 9; until(() => texts().includes('Fight'), 'meet'); run(38); btn('Fight'); run(1); let n = 0;
  until(() => { if (menu()) { run(10); btn(['Leaf Lash', 'Sap Sip', 'Leaf Lash', 'Bump'][n++ % 4]); run(3); } return texts().some(x => /What\\?/.test(x)) || home() || /dies|gone|Goodbye/.test(texts().join()); }, 'end'); console.log('rounds', n, texts().join('|')); });
clip('evolve', () => { until(() => home() || texts().some(x => /New skill/.test(x)), 'evolved'); console.log(texts().join('|')); });
if (!home()) { clip('learn', () => { run(50); }); }
weather = rain; more = [[3, 32], [0, 34], [15, 29]].map(([index, high]) => ({ index, high, low: high - 7 })); tide = { count: 1, data: [{ sunrise: { hour: 5, minute: 31 }, sunset: { hour: 18, minute: 5 } }] };
fresh(5, 3, { food: 80 }); clip('rain', () => run(20)); clip('forecast', () => { tap('b_w4'); run(80); btn("Close"); }); run(3);
weather = { index: 0, high: 30, low: 23 }; hour = 20; fresh(3, 3, { night: 1, form: 9, seen: 9, food: 80, fun: 80 }); clip('night', () => run(20)); hour = 10;
fresh(7, 3, { food: 80, fun: 80, eggs: [3, 7, 5], wins: 12 });
clip('quests', () => { tap('b_more'); run(3); press('Quests'); run(50); btn('Close'); }); run(8);
const msg = x => { const m = Buffer.from('\\x01\\x01\\x04\\x00PP1|' + x + '~', 'latin1'); bleRx(0, m.buffer.slice(m.byteOffset, m.byteOffset + m.length), m.length); };
// the pet page of the phone app: what the band says while the pet is fed, with the time of each message, for the phone to replay
const seen = n => Array.from({ length: n }, (_, i) => '0212201221'[(i * 7 + (i >> 3)) % 10]).join('');
fresh(5, 3, { night: 0, born: now - 74 * 3600000, food: 45, fun: 60, lv: 24, xp: 5, wins: 47, taste: '222222222222', dw: seen(64), df: seen(80), hall: [['Mochi', 2, 31, 96, 18], ['Basil', 12, 27, 71, 30]].map(([n, f, l, h, w]) => ({ n, f, l, h, w, by: '-' })) });
msg('W|0'); run(24); bleTx = [];
clip('sync', () => { const said = [], send = bleTx.push; bleTx.push = b => { const m = /PP1\\|(.*)~/.exec(b); if (m) said.push({ t: now - t0, m: m[1] }); return 1; };
  run(4); tap('b_nasi'); run(3); tap('b_apel'); run(24); bleTx.push = send; fs.writeFileSync(OUT + '/sync-said.txt', JSON.stringify({ now, said })); });
fresh(7, 3, { food: 80, fun: 80 });
clip('nav', () => { for (const [a, m, t] of [['S', 420, 'Lurus'], ['L', 200, 'Belok kiri'], ['L', 80, 'Belok kiri'], ['R', 150, 'Belok kanan'], ['R', 40, 'Belok kanan']]) { msg('N|' + a + '|' + m + '|' + t + '|Elm Road'); const p = period; run(Math.round(1500 / p)); } });
`;
new Function('require', 'ROOT', 'OUT', 'SEED', 'process', src + scenes)(require, root, out, Number(process.argv[3]) || 7, { argv: [] });
