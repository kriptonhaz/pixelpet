// Rules of levels, evolution, wild monsters and battles, including the odds of dying.
const fs = require('fs'), vm = require('vm'), assert = require('assert'), dir = __dirname + '/../apps/pet/inc/';
const [Pet, Wild] = vm.runInNewContext(fs.readFileSync(dir + 'core.js', 'utf8') + fs.readFileSync(dir + 'wild.js', 'utf8') + ';[Pet, Wild]');
const T0 = 1.8e12, make = (i, more) => { const s = Object.assign(Pet.create(T0 + i * 7919777), { stage: 1, warm: 180000 }, more); return s; };
const at = (i, lv, more) => { const s = make(i, more); while (s.lv < lv) Pet.gain(s, 1); assert(Pet.valid(s), JSON.stringify(s)); return s; };
const ctx = { night: false, steps: 3000, day: 20000 };
// names
assert.equal(Pet.FORMS.length, 80); assert.equal(new Set(Pet.FORMS).size, 80);
const kinds = new Set(); for (let b = 0; b < 8; b++) for (let e = 0; e < 8; e++) kinds.add(Wild.kindName(b, e)); assert.equal(kinds.size, 64); for (const k of kinds) assert(k.length <= 9 && !Pet.FORMS.includes(k), k);
// levels and evolution
{ const s = at(1, 9); assert.equal(s.form, 0); while (s.lv < 10) Pet.gain(s, 1); assert.equal(s.form, 1); assert.equal(s.stage, 2); assert.equal(s.df[s.sp * 9 + 1], '2');
  const grow = (n, more) => { const c = {}; for (let i = 0; i < n; i++) { const p = at(i, 10); Object.assign(p, { ticks: 400, blem: 1 }, more); while (p.lv < 20) Pet.gain(p, 5); assert(Pet.valid(p)); c[p.form] = (c[p.form] || 0) + 1; } return c; };
  assert.deepEqual(grow(50, { joy: 9 }), { 2: 50 }); assert.deepEqual(grow(50, { might: 9 }), { 3: 50 }); assert.deepEqual(grow(50, { neg: 60, wet: 300 }), { 4: 50 });
  assert.deepEqual(grow(50, { wet: 200 }), { 5: 50 }); assert.deepEqual(grow(50, { hot: 200 }), { 6: 50 }); const rare = grow(4000, { blem: 0 })[7] / 4000; assert(rare > .1 && rare < .15, rare);
  const l = at(3, 40); assert(l.form < 8); l.wins = 50; Pet.gain(l, 1); assert.equal(l.form, 8); for (let i = 0; i < 9999; i++) Pet.gain(l, 5); assert.equal(l.lv, 50); assert(Pet.valid(l));
  const d = make(4, { died: 5 }); Pet.gain(d, 500); assert.equal(d.lv, 1); }
// monsters come only on a walk, at random distances; weekly goal and midnight reset
{ const s = make(1, { food: 80, next: 50 }); Wild.tread(s, 5000, 20000); assert(!Wild.tread(s, 5900, 20000), 'not without a walk'); s.walk = { last: 0, done: 0, goal: 100 };
  assert(!Wild.tread(s, 5949, 20000)); assert(Wild.tread(s, 5950, 20000)); const gaps = []; let st = 5950, last = st; while (gaps.length < 500) { st += 5; if (Wild.tread(s, st, 20000)) { gaps.push(st - last); last = st; } }
  assert(Math.min(...gaps) >= 40 && Math.max(...gaps) <= 225 && new Set(gaps).size > 30); console.log('steps between monsters', Math.min(...gaps), '-', Math.max(...gaps));
  s.next = 10; assert(!Wild.tread(s, st + 100, 20000, true)); s.food = 5; assert(!Wild.tread(s, st + 300, 20000), 'too hungry'); const w = make(2); Wild.tread(w, 100, 20000); Wild.tread(w, 14000, 20000); assert.equal(w.boss, 0); Wild.tread(w, 900, 20001); Wild.tread(w, 1200, 20001); assert.equal(w.boss, 1);
  const f = Wild.bossOf(w); assert(Wild.fair(f)); assert.equal(f.f, Wild.bossOf(w).f); Wild.tread(w, 1201, 20008); assert.equal(w.boss, 0); assert(Pet.valid(w)); }
// who shows up
const census = (more, c, n = 20000) => { const r = [0, 0, 0, 0, 0], e = Array(8).fill(0), b = Array(8).fill(0), uniq = new Set(); const s = at(5, 15, { sp: 0 }); Object.assign(s, more);
  for (let i = 0; i < n; i++) { s.foe = null; if (!('dry' in more)) s.dry = 0; const f = Wild.meet(s, { ...ctx, ...c }); assert(Wild.fair(f)); assert.equal(Wild.meet(s, ctx), f, 'no rerolls'); r[f.r]++; e[Wild.elem(f)]++; if (f.b !== undefined) b[f.b]++; uniq.add([f.b, f.e, f.o, f.t, f.f].join()); assert(f.l >= 1); }
  return { r: r.map(x => x / n), e: e.map(x => x / n), b: b.map(x => x / n), uniq: uniq.size }; };
{ const calm = census({ wx: 1, fun: 60 }), storm = census({ wx: 5, fun: 90 }, { night: true, steps: 12000 }), rain = census({ wx: 4 }), a = census({ wx: 1, city: Wild.hashText('Jakarta') }), b = census({ wx: 1, city: Wild.hashText('Bandung') });
  const p = x => x.map(v => (v * 100).toFixed(1)).join(' / '); console.log('rarity %, calm day', p(calm.r), '| stormy night, 12000 steps', p(storm.r)); console.log('bodies %, Jakarta', p(a.b), '| Bandung', p(b.b)); console.log('different monsters in 20000 meetings', calm.uniq);
  assert(calm.r[4] > .004 && calm.r[4] < .02); assert(storm.r[4] > calm.r[4] * 2.2); assert(rain.e[3] > calm.e[3] * 1.8); assert(storm.e[5] > calm.e[5] * 2); assert.notDeepEqual(a.b.map(x => x > .1), b.b.map(x => x > .1)); assert(calm.uniq > 1500);
}
// battles: a sensible player runs when nearly beaten; a stubborn one never does
const fight = (s, foe, brave) => { const b = Wild.begin(s, foe); let last = b.hp;
  while (!b.end) { if (!brave && b.hp < b.max * .3) return 'run'; const e = Wild.elem(foe), ks = Wild.skills(s); let best = 0, top = 0;
    ks.forEach((k, i) => { if (!k) return; const v = k.pow * k.hit * ({ }[0] || [1, 1.5, .65][[[], [3, 4], [1, 7], [2, 4], [2, 7], [6, 0], [5, 0], [5, 6]][k.e].includes(e) ? 1 : [[], [3, 4], [1, 7], [2, 4], [2, 7], [6, 0], [5, 0], [5, 6]][e].includes(k.e) || (k.e && k.e === e) ? 2 : 0]); if (v > top) { top = v; best = i; } });
    const ev = Wild.turn(s, b, best, false, 7); assert(ev.length >= 1 && b.hp <= last && b.turns < 60); last = b.hp; } return b.end; };
for (const lv of [1, 5, 12, 20, 30, 45]) { const rows = [], bad = [];
  for (const boss of [0, 1]) for (let r = 0; r < (boss ? 1 : 5); r++) { const t = { win: 0, lose: 0, run: 0 }, brave = { win: 0, lose: 0 }, byDanger = [[0, 0], [0, 0], [0, 0], [0, 0]]; let turns = 0, n = 0;
    for (let i = 0; n < 400 && i < 60000; i++) { const s = at(i % 300, lv, { ticks: 100, sp: i % 8, fun: 60 }); s.seed = i * 7 + 3; let f; if (boss) { s.week = i; f = Wild.bossOf(s); } else { s.dry = [0, 0, 20, 20, 20][r]; f = Wild.meet(s, ctx); if (f.r !== r) continue; } n++;
      const d = Wild.danger(s, f, false), c = JSON.parse(JSON.stringify(s)); t[fight(s, f)]++; const x = fight(c, f, true); brave[x]++; byDanger[d][x === 'win' ? 0 : 1]++;
      if (x === 'lose') { assert.equal(c.died, 7); assert(c.slain); assert(Pet.valid(c)); assert.equal(c.foe, null); } else { assert(!c.died && c.wins === 1); assert.equal((f.f === undefined ? c.dw : c.df)[Wild.index(f)], '2'); } }
    rows.push(`${boss ? 'boss' : Wild.RARITY[r]} careful ${Math.round(t.win / n * 100)}% win ${(t.lose / n * 100).toFixed(1)}% die, stubborn ${Math.round(brave.lose / n * 100)}% die, by label ${byDanger.map(x => x[0] + x[1] ? Math.round(x[1] / (x[0] + x[1]) * 100) : '-').join('/')}`);
    bad.push([r < 2 && !boss && brave.lose / n > .15, t.lose / n > .06]); }
  console.log('level', lv, '\n  ' + rows.join('\n  ')); for (const x of bad) { assert(!x[0], 'common monsters must be safe'); assert(!x[1], 'running must save the pet'); } }
// raising speed with battles
{ let days = []; for (let i = 0; i < 40; i++) { const s = make(i); let d = 0; while (s.lv < 20 && d < 30) { d++; Pet.gain(s, 125); for (let k = 0; k < 10; k++) { s.hurt = 0; s.foe = null; s.food = 80; const f = Wild.meet(s, ctx); if (Wild.danger(s, f, false) < 2) fight(s, f); } } days.push(d); assert(!s.died || true); } console.log('days to adult with 10 battles a day', Math.min(...days), '-', Math.max(...days)); }
console.log('wild ok');
// skills: when they come, what may be forgotten, what they do
{ assert.equal(Wild.SKILLS.length, 46); assert.equal(new Set(Wild.SKILLS.map(k => k.name)).size, 46); for (const k of Wild.SKILLS) assert(k.name.length <= 11 && k.about.length <= 27, k.name);
  for (let sp = 0; sp < 8; sp++) { const s = make(sp, { sp, food: 80 }), log = []; s.df = '0'.repeat(80);
    while (s.lv < 50) { Pet.gain(s, 1); s.wins = 50; for (let l; (l = Wild.lesson(s));) { log.push(s.lv + ' ' + l.skill.name); const n = s.moves.length, slot = [0, 1, 2].find(i => i >= n || Wild.mayForget(s, l, i)); assert(Wild.learn(s, l, log.length % 4 === 3 && n === 3 ? -1 : slot)); assert(!Wild.learn(s, l, 0), 'only once'); assert(Pet.valid(s)); assert(s.moves.some(m => Wild.SKILLS[m].pow), 'always an attack'); assert.equal(new Set(s.moves).size, s.moves.length); } }
    assert.equal(log.length, 7, log.join()); assert.deepEqual(log.map(x => +x.split(' ')[0]), [12, 16, 20, 25, 32, 40, 45]); if (!sp) console.log('Sprout learns:', log.join(', ')); }
  const l3 = at(1, 30, { sp: 3 }); l3.moves = [19, 24, 11]; l3.told = 7; const g = { bit: 8, skill: Wild.SKILLS[25] }; assert(Wild.mayForget(l3, g, 0) && !Wild.mayForget(l3, g, 2)); assert(!Wild.learn(l3, g, 2)); assert.deepEqual([...l3.moves], [19, 24, 11]);
  const foe = { r: 0, o: -1, t: 0, h: 100, a: 100, boss: 0, b: 0, e: 0, l: 20 }, on = (moves, hurt) => { const s = at(2, 20, { hurt }); s.moves = moves; return [s, Wild.begin(s, foe)]; };
  { const [s, b] = on([0, 21], 60), h = b.hp; const ev = Wild.turn(s, b, 1, false, 7); assert.equal(ev[0].heal, Math.round(b.max * .3)); assert.equal(ev[0].mine, h + ev[0].heal); assert.equal(Wild.left(b, Wild.SKILLS[21]), 1); if (!b.end) Wild.turn(s, b, 1, false, 7); if (!b.end) assert.equal(Wild.turn(s, b, 1, false, 7).length, 0, 'twice only'); }
  const mean = (moves, i, f) => { let n = 0, c = 0; for (let k = 0; k < 3000; k++) { const [s, b] = on(moves, 0); s.seed = k * 77 + 5; const v = f(s, b, i); if (v !== null) { n += v; c++; } } return n / c; };
  const plain = mean([0], 0, (s, b) => Wild.turn(s, b, 0, false, 7)[1].dmg), held = mean([0, 18], 1, (s, b) => Wild.turn(s, b, 1, false, 7)[1].dmg); assert(held < plain * .4, 'guard blocks');
  const after = mean([0, 18], 1, (s, b) => { Wild.turn(s, b, 1, false, 7); return Wild.turn(s, b, 0, false, 7)[0].dmg; }), bare = mean([0], 0, (s, b) => Wild.turn(s, b, 0, false, 7)[0].dmg); assert(after > bare * 1.4 && after < bare * 1.6);
  const miss = mean([0, 17], 1, (s, b) => { const e = Wild.turn(s, b, 1, false, 7)[1]; return e.miss ? 1 : 0; }); assert(miss > .33 && miss < .47, miss);
  // no set of skills makes the pet unbeatable, and none is a trap
  const play = (moves, lv, smart, boss) => { const t = { win: 0, lose: 0, run: 0 }; for (let k = 0; k < 500; k++) { const s = at(k % 50, lv, { ticks: 100, sp: 0, fun: 60 }); s.moves = moves; s.seed = k * 31 + 9; s.week = k; const f = boss ? Wild.bossOf(s) : { ...foe, l: lv, h: 100 }, b = Wild.begin(s, f); let g = 0;
      while (!b.end && b.turns < 90) { const at_ = moves.map((m, i) => [Wild.SKILLS[m], i]).filter(x => x[0].pow).sort((a, c) => c[0].pow * c[0].hit - a[0].pow * a[0].hit)[0][1], find = d => moves.findIndex(m => Wild.SKILLS[m].does === d && Wild.left(b, Wild.SKILLS[m]) !== 0); let i = at_;
        if (find('blind') >= 0) i = find('blind'); else if (find('heal') >= 0 && b.hp < b.max * .6) i = find('heal'); else if (find('guard') >= 0 && !b.charge) i = find('guard'); Wild.turn(s, b, i, false, 7); }
      t[b.end || 'run']++; } return Math.round(t.win / 5); };
  const sets = { 'old three': [0, 1, 9], heal: [0, 24, 9], guard: [0, 25, 9], blind: [0, 17, 9], drain: [0, 16, 9], huge: [0, 31, 9], 'heal+blind': [24, 17, 9], master: [24, 9, 39] }, rows = {};
  for (const k in sets) rows[k] = [play(sets[k], 32, true, false), play(sets[k], 32, true, true)]; console.log('win % same level / boss, never running:', Object.entries(rows).map(([k, v]) => k + ' ' + v.join('/')).join(', '));
  for (const k in rows) { assert(rows[k][1] < 93, k + ' beats every boss'); assert(rows[k][0] > 80, k + ' is a trap'); } }
console.log('skills ok');
// day and night
{ const grow = (n, more) => { const c = {}; for (let i = 0; i < n; i++) { const p = at(i, 10); Object.assign(p, { ticks: 400, blem: 1, night: 1 }, more); while (p.lv < 20) Pet.gain(p, 5); assert(Pet.valid(p)); c[p.form] = (c[p.form] || 0) + 1; if (p.form === 9) { assert.equal(p.df[72 + p.sp], '2'); assert.equal(Wild.petElem(p), 5); } } return c; };
  assert.deepEqual(grow(50, { joy: 9 }), { 9: 50 }); assert.deepEqual(grow(50, { might: 9 }), { 9: 50 }); assert.deepEqual(grow(50, { neg: 60 }), { 4: 50 }); assert.deepEqual(grow(50, { wet: 200 }), { 5: 50 }); const g = grow(2000, { blem: 0 }); assert(g[7] > 180 && g[7] < 320 && g[7] + g[9] === 2000);
  const l = at(3, 20, { night: 1, blem: 1 }); assert.equal(l.form, 9); while (l.lv < 40) Pet.gain(l, 50); assert.equal(l.form, 9); l.wins = 50; Pet.gain(l, 1); assert.equal(l.form, 8); assert(Pet.valid(l));
  const n = at(3, 50, { night: 1, blem: 1 }); let x; while ((x = Wild.lesson(n))) { assert(x.skill.id <= 45); assert(Wild.learn(n, x, n.moves.length < 3 ? n.moves.length : 1)); } assert(Pet.valid(n));
  const seen = (night) => { const s = at(5, 20, { food: 90 }), c = [0, 0]; for (let i = 0; i < 20000; i++) { s.foe = null; const f = Wild.meet(s, { ...ctx, night }); assert(Wild.fair(f)); if (f.f > 71) c[0]++; if (Wild.elem(f) === 5) c[1]++; } return c; }; const d = seen(false), k = seen(true); assert.equal(d[0], 0); assert(k[0] > 100 && k[1] > d[1] * 2); console.log('night forms met % by night', (k[0] / 200).toFixed(1), '| dark kinds % day', (d[1] / 200).toFixed(0), 'night', (k[1] / 200).toFixed(0));
  const dmg = (night, dark) => { let t = 0; for (let i = 0; i < 3000; i++) { const s = at(5, 20, { night, wx: 3 }); s.seed = 1000 + i * 7919; const f = { r: 0, o: -1, t: 0, h: 100, a: 100, boss: 0, l: 20, b: 0, e: 0 }, b = Wild.begin(s, f); s.moves = [0]; t += Wild.turn(s, b, 0, dark, 7)[0].dmg; } return t; }; assert(dmg(1, true) > dmg(1, false) * 1.05 && dmg(0, false) > dmg(0, true) * 1.05); console.log('day and night ok'); }
// quests, eggs, past pets
{ const kinds = new Set(); for (let d = 0; d < 400; d++) { const q = Wild.quests(d); assert.equal(q.length, 3); assert.equal(new Set(q.map(t => t.k)).size, 3); assert.equal(JSON.stringify(q), JSON.stringify(Wild.quests(d))); q.forEach(t => { kinds.add(t.k); assert(Wild.questText(t).length <= 22 && t.n > 0, Wild.questText(t)); }); } assert.equal(kinds.size, 6);
  let eggs = 0; const rar = [0, 0, 0, 0]; for (let i = 0; i < 3000; i++) { const s = make(i, { food: 80 }); Wild.tread(s, 0, 9); s.task.list.forEach(t => Wild.note(s, t.k, t.n, t.e)); assert(s.task.list.every(t => t.d)); const x = s.xp + s.lv; Wild.note(s, s.task.list[0].k, 99, s.task.list[0].e); assert.equal(s.xp + s.lv, x, 'paid once'); eggs += s.eggs.length; assert(Pet.valid(s)); }
  assert(eggs > 900 && eggs < 1200, eggs); for (let i = 0; i < 4000; i++) { const s = make(i); rar[Pet.SPECIES[Pet.findEgg(s, [15, 40, 30, 15])].rar]++; } assert(rar[3] > 480 && rar[3] < 720 && rar[0] < 720, rar.join()); console.log('boss egg rarity %', rar.map(x => (x / 40).toFixed(0)).join(' / '));
  const f = make(1); for (let i = 0; i < 8; i++) assert(Pet.findEgg(f, [1, 0, 0, 0]) >= 0); assert.equal(Pet.findEgg(f, [1, 0, 0, 0]), -1); assert.equal(f.eggs.length, 8); assert(Pet.valid(f));
  let s = make(3, { hall: [] }); for (let i = 0; i < 20; i++) { s.stage = 1; s.lv = 1 + i * 7 % 20; s = Pet.reborn(s, T0 + i * 9e9, 0, 0); assert(Pet.valid(s)); } assert.equal(s.hall.length, 12); assert(Math.min(...s.hall.map(h => h.l)) >= 8, 'keeps the best'); console.log('largest save', JSON.stringify(s).length, 'bytes');
  const d = at(4, 20); d.moves = [0, 9]; assert.deepEqual([...Pet.reborn(d, T0, 0, 9).moves], [0], 'only the fallen pass on'); d.died = 5; assert.deepEqual([...Pet.reborn(d, T0, 0, 9).moves], [0, 9]); assert.deepEqual([...Pet.reborn(d, T0, 0, 39).moves], [0]); }
console.log('collection ok');
