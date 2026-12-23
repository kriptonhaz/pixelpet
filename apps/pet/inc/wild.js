// Wild monsters and battles. Pure rules, like core.js: every chance comes from
// the pet's own seed, and a turn is decided before anything of it is shown.
const Wild = (() => {
  const { random, clamp } = Pet;
  const ELEM = ['Normal', 'Leaf', 'Fire', 'Water', 'Earth', 'Dark', 'Light', 'Royal'];
  const BEATS = [[], [3, 4], [1, 7], [2, 4], [2, 7], [6, 0], [5, 0], [5, 6]];
  const RARITY = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary'];
  const CHANCE = [60, 26, 9, 4, 1];
  // 64 kinds, each with its own shape: rows are groups, columns the elements.
  // Ornament, trait, strength and level then make each meeting its own.
  const NAMES = ('Caracol Hongolo Velario Globino Topolo Aranox Estrelin Abejor ' +
    'Gotito Cactoro Carbonel Medusel Lombrix Ojonero Nubelo Cofretto ' +
    'Ratonel Orugal Farolux Pulpero Alacrix Murciel Lunario Escarabix ' +
    'Buholo Troncor Torador Cangrix Totemor Cuervix Cisnelo Caballix ' +
    'Erizal Dentiflor Chilindro Hipocar Rocolith Calavor Cristalo Faraonix ' +
    'Osuno Calabrix Salamar Tortuno Mamutor Diablin Polillux Lampario ' +
    'Lanudo Bulbino Volcanix Balenor Cornudon Fantasmo Nievolo Leoncio ' +
    'Conejin Ananazo Flamavis Ranario Vasijor Segadox Unicorio Serpentor').split(' ');
  const TRAIT = ['', 'Swift', 'Tough', 'Fierce', 'Lucky', 'Timid'];
  const PET_ELEM = [1, 6, 4, 5, 3, 3, 2, 2], FORM_ELEM = [-1, -1, 6, 4, 5, 3, 2, 6, 7];
  // Skills by number, as kept in s.moves: 0 Bump, then per species and per adult
  // form. do: what it does besides, or instead of, damage. uses: per battle.
  const HEAL = { pow: 0, hit: 1, does: 'heal', uses: 2, about: 'Heals 30%, twice' };
  const GUARD = { pow: 0, hit: 1, does: 'guard', about: 'Blocks, next hit is harder' };
  const BLIND = { pow: 0, hit: 1, does: 'blind', uses: 1, about: 'Enemy misses more' };
  const DRAIN = { pow: 1, hit: 0.95, does: 'drain', about: 'Steals health' };
  const HUGE = { pow: 2.3, hit: 0.55, about: 'Huge, but often misses' };
  const PLAIN = { pow: 1.2, hit: 0.92, about: 'Solid attack' }, FORM = { pow: 1.45, hit: 0.82, about: 'Strong attack' }, LAST = { pow: 1.7, hit: 0.85, about: 'Master attack' };
  const SKILLS = [['Bump', 0, { pow: 1, hit: 1, about: 'Never misses' }],
    ['Leaf Lash', 1, PLAIN], ['Sky Peck', 6, PLAIN], ['Rock Toss', 4, PLAIN], ['Shade Paw', 5, PLAIN],
    ['Ice Slide', 3, PLAIN], ['Bubble Pop', 3, PLAIN], ['Flame Dash', 2, PLAIN], ['Ember Spit', 2, PLAIN],
    ['Star Dance', 6, FORM], ['Quake Slam', 4, FORM], ['Night Claw', 5, FORM], ['Tidal Wave', 3, FORM], ['Solar Flare', 2, FORM], ['Moonbeam', 6, FORM], ['Crown Burst', 7, FORM],
    ['Sap Sip', 1, DRAIN], ['Dust Wing', 6, BLIND], ['Rock Skin', 4, GUARD], ['Cat Nap', 5, HEAL],
    ['Ice Wall', 3, GUARD], ['Regrow', 3, HEAL], ['Smoke Veil', 2, BLIND], ['Fire Fang', 2, DRAIN],
    ['Cheer Up', 6, HEAL], ['Iron Guard', 4, GUARD], ['Soul Sip', 5, DRAIN], ['Mist Veil', 3, BLIND], ['Sun Burst', 2, HUGE], ['Moon Kiss', 6, DRAIN], ['Royal Rest', 7, HEAL],
    ['Vine Trap', 1, HUGE], ['Sky Dive', 6, HUGE], ['Landslide', 4, HUGE], ['Big Pounce', 5, HUGE],
    ['Avalanche', 3, HUGE], ['Whirlpool', 3, HUGE], ['Wildfire', 2, HUGE], ['Inferno', 2, HUGE],
    ['Big Finale', 6, LAST], ['Meteor Hit', 4, LAST], ['Void Claw', 5, LAST], ['Monsoon', 3, LAST], ['Supernova', 2, LAST], ['Eclipse', 6, LAST], ['Royal Rage', 7, LAST]
  ].map((x, id) => Object.assign({ id, name: x[0], e: x[1] }, x[2]));
  // When each skill is offered, in order. bit marks it as answered in s.told.
  const path = (s) => s.form === 9 ? 4 : s.form;            // night forms learn the dark skills
  const LESSONS = [
    { bit: 1, id: (s) => s.lv >= 12 ? s.sp + 1 : -1 }, { bit: 2, id: (s) => s.lv >= 16 ? s.sp + 16 : -1 },
    { bit: 4, id: (s) => s.form > 1 ? Math.min(14, path(s) + 7) : -1 }, { bit: 8, id: (s) => s.lv >= 25 && s.form > 1 ? path(s) + 22 : -1 },
    { bit: 16, id: (s) => s.lv >= 32 ? s.sp + 31 : -1 }, { bit: 64, id: (s) => s.form === 8 ? 15 : -1 },
    { bit: 32, id: (s) => s.lv >= 45 && s.form > 1 ? path(s) + 37 : -1 }];
  const FOE_SKILL = ['Tackle', 'Vine Whip', 'Fire Puff', 'Splash Jet', 'Mud Shot', 'Dark Bite', 'Glare', 'Gold Rush'];
  const NEAR = 40, FAR = 220, TREK = 15000;                 // steps between monsters on a walk, weekly goal
  const SIZE = [0.8, 0.9, 1, 1.12, 1.25], REWARD = [1, 1.4, 2, 3, 5];

  // Same place and same day give the same residents, without storing a list.
  function hash(a, b) {
    let h = (a * 31 + b * 7919 + 17) % 2147483647;
    for (let i = 0; i < 3; i++) h = h * 16807 % 2147483647;
    return h;
  }
  function hashText(t) {
    let h = 7;
    for (let i = 0; i < t.length; i++) h = (h * 131 + t.charCodeAt(i)) % 2147483647;
    return h;
  }
  function roll(s, weights) {
    let r = random(s) * weights.reduce((a, b) => a + b, 0), i = 0;
    while (i < weights.length - 1 && r >= weights[i]) r -= weights[i++];
    return i;
  }
  const between = (s, a, b) => a + Math.floor(random(s) * (b - a + 1));

  // Three quests a day, the same all day. k: kind, n: goal, p: progress, d: done.
  function quests(day) {
    const kinds = ['steps', 'win', 'elem', 'love', 'score', 'walk'], out = [];
    for (let i = 0; out.length < 3; i++) {
      const h = hash(day, 200 + i), k = kinds[h % 6], v = Math.floor(h / 6);
      if (out.some((t) => t.k === k)) continue;
      out.push({ k, n: { steps: 2000 + v % 4 * 1000, win: 1 + v % 3, elem: 1, love: 2 + v % 2, score: 5 + v % 6, walk: 1 + v % 2 }[k], e: k === 'elem' ? 1 + v % 6 : 0, p: 0, d: 0 });
    }
    return out;
  }
  const many = (n, word) => n + ' ' + word + (n > 1 ? 's' : '');
  const questText = (t) => ({ steps: 'Walk ' + t.n + ' steps', win: 'Win ' + many(t.n, 'battle'), elem: 'Beat a ' + ELEM[t.e].toLowerCase() + ' type',
    love: 'Feed ' + t.n + ' favorites', score: 'Score ' + t.n + ' in a game', walk: 'Finish ' + many(t.n, 'walk') })[t.k];
  // Something happened that a quest may be waiting for.
  function note(s, k, n, e) {
    if (!s.task || s.stage === 0 || s.died) return;
    s.task.list.forEach((t) => {
      if (t.d || t.k !== k || (k === 'elem' && t.e !== e)) return;
      t.p = Math.min(t.n, k === 'score' ? Math.max(t.p, n) : t.p + n);
      if (t.p < t.n) return;
      t.d = 1;
      s.task.say = 'Quest done! +' + (10 + s.lv) + ' XP';
      Pet.gain(s, 10 + s.lv);
    });
    if (s.task.egg || !s.task.list.every((t) => t.d)) return;
    s.task.egg = 1;
    s.task.say = 'All quests done!';
    if (random(s) < 0.35 && Pet.findEgg(s, [40, 35, 18, 7]) >= 0) s.task.say = 'All done! You got an egg!';
  }

  // Steps count while the app is closed too. day = local day number. Returns
  // true when a monster jumps out, which only happens on a walk.
  function tread(s, steps, day, quiet) {
    if (!s.task || s.task.day !== day) s.task = { day, list: quests(day), egg: 0, say: '' };
    const week = Math.floor((day + 3) / 7);
    if (s.week !== week) { s.week = week; s.trek = 0; s.boss = 0; }
    if (s.tread < 0) { s.tread = steps; return false; }
    if (steps === s.tread) return false;
    const d = steps < s.tread ? steps : steps - s.tread;    // the counter resets at midnight
    s.tread = steps;
    if (s.stage === 0 || s.died) return false;
    s.trek += d;
    note(s, 'steps', d);
    if (s.boss === 0 && s.trek >= TREK) s.boss = 1;
    if (!s.walk || quiet || Pet.canPlay(s) !== 'ok') return false;
    s.next -= d;
    if (s.next > 0) return false;
    s.next = between(s, NEAR, FAR);
    return true;
  }

  function chances(s, night, steps) {
    let luck = (night ? 1.3 : 1) * ([1, 1, 1.1, 1, 1.2, 1.6, 1.5, 1.4][s.wx] || 1);
    luck *= steps >= 10000 ? 1.8 : steps >= 5000 ? 1.35 : 1;
    luck *= 1 + Math.min(20, s.dry) * 0.08;                 // long without luck: better odds
    if (s.fun > 80) luck *= 1.15;
    return CHANCE.map((c, i) => i < 2 ? c : c * luck);
  }

  function elements(s, night, day) {
    const w = [2, 1, 1, 1, 1, 1, 1, 0.2], add = (i, n) => { w[i] += n; };
    [[], [[1, 2], [6, 1]], [[2, 4], [4, 1]], [[4, 2]], [[3, 4], [1, 1]], [[3, 3], [7, 0.8]], [[3, 3], [6, 2]], [[5, 3]]][s.wx].forEach((x) => add(x[0], x[1]));
    if (night) { add(5, 4); w[6] *= 0.3; } else { w[5] *= 0.5; add(6, 1); }
    if (s.city) add(hash(s.city, 3) % 7, 3);                            // the town has its own element
    if (s.spot) add(hash(s.spot, 5) % 7, 2);                // and so has the last road
    add(hash(day, 11) % 7, 1.5);
    return w;
  }

  function bodies(s, day) {
    const w = [1, 1, 1, 1, 1, 1, 1, 1];
    for (let i = 0; i < 3 && s.city; i++) w[hash(s.city, 20 + i) % 8] += 3;
    if (s.spot) w[hash(s.spot, 30) % 8] += 2;
    w[hash(day, 40) % 8] += 2;                              // today's visitor
    return w;
  }

  // ctx: night, steps (today), day
  function meet(s, ctx) {
    if (s.foe) return s.foe;
    const r = roll(s, chances(s, ctx.night, ctx.steps));
    s.dry = r >= 2 ? 0 : s.dry + 1;
    const foe = { r, o: -1, t: random(s) < 0.45 ? between(s, 1, 5) : 0, h: between(s, 85, 115), a: between(s, 85, 115), boss: 0 };
    const gap = [[-4, -2], [-3, -1], [-2, 0], [-1, 1], [1, 3]][r];
    foe.l = Math.max(1, s.lv + between(s, gap[0], gap[1]));
    if (r === 2 || r === 4) {                               // somebody else's pet, gone wild
      const el = elements(s, ctx.night, ctx.day), list = [], w = [];
      for (let i = 0; i < Pet.FORMS.length; i++) {
        const f = i < 72 ? i % 9 : 2;
        if (i > 71 && !ctx.night) continue;                 // these only come out after dark
        if (r === 4 ? f < 7 : f > 6 || (f === 0) !== (foe.l < 6) || (f > 1 && foe.l < 12)) continue;
        list.push(i); w.push(el[formElem(i)]);
      }
      foe.f = list[roll(s, w)];
    } else {
      foe.b = roll(s, bodies(s, ctx.day));
      foe.e = roll(s, elements(s, ctx.night, ctx.day));
      if (r === 1) foe.o = between(s, 0, 4);
      if (r === 3) { foe.o = between(s, 5, 7); if (!foe.t) foe.t = between(s, 1, 4); }
    }
    Pet.mark(s, foe.f === undefined ? 'dw' : 'df', index(foe), 1);
    return (s.foe = foe);
  }

  function bossOf(s) {
    const h = hash(s.week, 77);
    return { r: 4, o: -1, t: 1 + h % 4, h: 120, a: 92, boss: 1, l: Math.max(3, s.lv + 2), f: h % 8 * 9 + 8 };
  }

  const formElem = (i) => { const e = i > 71 ? 5 : FORM_ELEM[i % 9]; return e < 0 ? PET_ELEM[Math.floor(i / 9)] : e; };
  const elem = (foe) => foe.f === undefined ? foe.e : formElem(foe.f);
  const index = (foe) => foe.f === undefined ? foe.b * 8 + foe.e : foe.f;
  const kindName = (b, e) => NAMES[b * 8 + e];
  const name = (foe) => foe.f === undefined ? kindName(foe.b, foe.e) : Pet.FORMS[foe.f];
  const image = (foe) => foe.f === undefined ? 'm' + foe.b + foe.e + '.png' : 'p' + foe.f + '.png';
  const fair = (foe) => !!foe && ['r', 't', 'h', 'a', 'l', 'boss'].every((k) => typeof foe[k] === 'number')
    && (foe.f === undefined ? foe.b >= 0 && foe.b < 8 && foe.e >= 0 && foe.e < 8 : foe.f >= 0 && foe.f < Pet.FORMS.length);

  function skills(s) {
    return [0, 1, 2].map((i) => i < s.moves.length ? SKILLS[s.moves[i]] : null);
  }
  // The next skill the pet wants to learn, or null.
  function lesson(s) {
    if (s.stage === 0 || s.died) return null;
    for (let i = 0; i < LESSONS.length; i++) {
      const l = LESSONS[i], id = Math.floor(s.told / l.bit) % 2 ? -1 : l.id(s);
      if (id >= 0 && s.moves.indexOf(id) < 0) return { bit: l.bit, skill: SKILLS[id] };
    }
    return null;
  }
  // slot 0..2 to forget that skill, -1 to skip. A pet always keeps an attack.
  const mayForget = (s, l, slot) => !!l.skill.pow || s.moves.some((m, i) => i !== slot && SKILLS[m].pow > 0);
  function learn(s, l, slot) {
    if (Math.floor(s.told / l.bit) % 2) return false;
    if (slot >= 0) {
      if (slot < s.moves.length && !mayForget(s, l, slot)) return false;
      s.moves[Math.min(slot, s.moves.length)] = l.skill.id;
    }
    s.told += l.bit;
    return true;
  }

  const life = (lv) => 20 + lv * 3, force = (lv) => 4 + lv * 0.6;
  const effect = (e, against) => BEATS[e].indexOf(against) >= 0 ? 1.5 : BEATS[against].indexOf(e) >= 0 || (e && e === against) ? 0.65 : 1;
  // Water hits harder in the rain, fire in the heat, dark at night, light and leaf in the sun.
  const sky = (s, night, e) => (e === 3 && s.wx >= 4 && s.wx <= 6) || (e === 2 && s.wx === 2) || (e === 5 && night)
    || ((e === 1 || e === 6) && s.wx === 1 && !night) ? 1.2 : 1;
  const petElem = (s) => formElem(Pet.formId(s.sp, s.form));

  // Day pets are at their best by day, night pets after dark.
  const prime = (s, night) => !!s.night === !!night ? 1.1 : 1;

  function begin(s, foe) {
    const max = life(s.lv), top = Math.round(life(foe.l) * SIZE[foe.r] * foe.h / 100 * (foe.t === 2 ? 1.2 : 1));
    return { foe, max, hp: Math.max(1, Math.round(max * (1 - s.hurt / 100))), top, fhp: top, turns: 0, used: {}, blind: false, charge: false };
  }
  const foePower = (foe) => force(foe.l) * foe.a / 100 * (foe.t === 3 ? 1.2 : foe.t === 5 ? 0.8 : 1) * 0.72;

  // A rough guess for the player before the fight: 0 easy .. 3 deadly.
  function danger(s, foe, night) {
    const b = begin(s, foe), e = elem(foe);
    const mine = Math.max.apply(null, skills(s).filter(Boolean).map((k) => force(s.lv) * prime(s, night) * k.pow * k.hit * effect(k.e, e) * sky(s, night, k.e)));
    const his = foePower(foe) * (1 + effect(e, petElem(s)) * 1.1 * sky(s, night, e)) / 2;
    const edge = (b.hp / his) / (b.fhp / mine);
    return edge > 2 ? 0 : edge > 1.4 ? 1 : edge > 1 ? 2 : 3;
  }

  function strike(s, night, by, power, e, target, hit, crit) {
    const out = { by, e, miss: random(s) > hit, dmg: 0, eff: effect(e, target), crit: random(s) < crit };
    if (!out.miss) out.dmg = Math.max(1, Math.round(power * out.eff * sky(s, night, e) * (0.88 + random(s) * 0.24) * (out.crit ? 1.5 : 1)));
    return out;
  }

  const left = (b, k) => k.uses ? k.uses - (b.used[k.id] || 0) : -1;   // -1: as often as you like

  // Plays skill i and the answer. Returns what happened, in order; b.end is set
  // to 'win' or 'lose'. A lost battle ends the pet's life.
  function turn(s, b, i, night, now) {
    const k = skills(s)[i], foe = b.foe, fe = elem(foe), out = [];
    if (!k || b.end || left(b, k) === 0) return out;
    b.turns++;
    b.used[k.id] = (b.used[k.id] || 0) + 1;
    let a, guard = false;
    if (k.pow) {
      a = strike(s, night, 'me', force(s.lv) * prime(s, night) * k.pow * (b.charge ? 1.5 : 1), k.e, fe, k.hit * (foe.t === 1 ? 0.88 : 1), 0.08);
      b.charge = false;
      b.fhp = Math.max(0, b.fhp - a.dmg);
      a.left = b.fhp;
    } else a = { by: 'me', e: k.e, does: k.does };
    if (k.does === 'guard') { guard = true; b.charge = true; }
    if (k.does === 'blind') b.blind = true;
    const back = k.does === 'heal' ? b.max * 0.3 : k.does === 'drain' ? a.dmg * 0.5 : 0;
    if (back) { a.heal = Math.min(b.max - b.hp, Math.round(back)); b.hp += a.heal; a.mine = b.hp; }
    a.name = k.name;
    out.push(a);
    if (b.fhp > 0) {
      const own = random(s) < 0.5, z = strike(s, night, 'foe', foePower(foe) * (own ? 1.1 : 1), own ? fe : 0, petElem(s), (own ? 0.9 : 0.96) * (b.blind ? 0.65 : 1), foe.t === 4 ? 0.18 : 0.06);
      if (guard && !z.miss) { z.dmg = Math.max(1, Math.round(z.dmg * 0.3)); z.blocked = true; }
      z.name = own ? FOE_SKILL[fe] : 'Bump';
      b.hp = Math.max(0, b.hp - z.dmg);
      z.left = b.hp;
      out.push(z);
    }
    s.hurt = clamp(100 - b.hp * 100 / b.max);
    if (b.fhp <= 0) win(s, b);
    else if (b.hp <= 0) { b.end = 'lose'; s.died = now; s.walk = null; s.slain = name(foe); s.foe = null; }
    return out;
  }

  function win(s, b) {
    const foe = b.foe;
    b.end = 'win';
    s.wins++; s.kills++;
    s.might++;
    s.fun = clamp(s.fun + 8);
    s.food = clamp(s.food - 4);
    Pet.mark(s, foe.f === undefined ? 'dw' : 'df', index(foe), 2);
    if (foe.boss) s.boss = 2; else s.foe = null;
    b.was = s.lv;
    b.xp = Math.round((3 + foe.l * 0.5) * (foe.boss ? 6 : REWARD[foe.r]));
    Pet.gain(s, b.xp);
    note(s, 'win', 1);
    note(s, 'elem', 1, elem(foe));
    if (foe.boss || random(s) < 0.05) b.egg = Pet.findEgg(s, foe.boss ? [15, 40, 30, 15] : [60, 25, 11, 4]);   // -1: no room
  }

  return { ELEM, RARITY, TRAIT, NEAR, FAR, TREK, hash, hashText, tread, meet, bossOf, chances, elements, bodies, elem, index, kindName, name, image, fair, quests, questText, count: many, note,
           SKILLS, skills, lesson, mayForget, learn, left, begin, danger, turn, petElem };
})();
