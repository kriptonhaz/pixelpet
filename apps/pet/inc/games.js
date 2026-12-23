// Mini games, one tap each. Pure logic on a 192x490 screen; positions move by
// elapsed time, so a slow frame rate changes smoothness but not difficulty.
const Games = (() => {
  const W = 192, PET_W = 64, PET_H = 64, TOP = 60, GROUND = 420, TRACK = 330, BELT = 380;
  const LIST = [{ id: 'fly', name: 'Fly', help: 'Tap to fly' },
                { id: 'run', name: 'Jump', help: 'Tap to jump' },
                { id: 'catch', name: 'Catch', help: 'Tap to turn around' }];
  const HEAD = [0, 37, 31, 25];   // above this much of the picture nothing counts as a hit
  const PIPE = 34, GAP = 180, BELT_ITEM = 50;
  const CACTI = [{ w: 24, h: 32 }, { w: 28, h: 44 }];
  const hits = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;

  function create(kind, stage, rnd) {
    const g = { kind, stage, rnd, score: 0, over: false, on: false, t: 0, v: 0, dir: 1, lives: 3, wait: 0, things: [],
                x: kind === 2 ? 63 : 14, y: kind === 0 ? 200 : kind === 1 ? TRACK - PET_H : BELT - PET_H };
    if (kind === 0) g.things = [pipe(g, 230, 240), pipe(g, 390, 240)];
    return g;
  }

  function pipe(g, x, near) {
    const mid = Math.max(170, Math.min(310, near + (g.rnd() - 0.5) * 200));
    return { x, w: PIPE, mid, done: false };
  }

  function body(g) {
    return { x: g.x + 16, y: g.y + HEAD[g.stage] + 3, w: 34, h: PET_H - HEAD[g.stage] - 6 };
  }

  function tap(g) {
    if (g.over) return;
    g.on = true;
    if (g.kind === 0) g.v = -290;
    else if (g.kind === 1) { if (g.y >= TRACK - PET_H - 6) g.v = -430; }
    else g.dir = -g.dir;
  }

  function step(g, dt) {
    if (!g.on) return;
    const n = Math.ceil(Math.min(dt, 0.15) / 0.025), part = Math.min(dt, 0.15) / n;
    for (let i = 0; i < n && !g.over; i++) {               // small steps keep slow frames fair
      g.t += part;
      [fly, run, belt][g.kind](g, part);
    }
  }

  function fly(g, dt) {
    g.v = Math.min(360, g.v + 900 * dt);
    g.y = Math.max(TOP - HEAD[g.stage], g.y + g.v * dt);
    const speed = Math.min(115, 75 + g.score * 2), me = body(g);
    g.things.forEach((p) => {
      p.x -= speed * dt;
      if (!p.done && p.x + PIPE < me.x) { p.done = true; g.score++; }
    });
    if (g.things[0].x < -PIPE) {
      const last = g.things[1];
      g.things = [last, pipe(g, last.x + 160, last.mid)];
    }
    if (me.y + me.h >= GROUND) g.over = true;
    g.things.forEach((p) => {
      if (p.x < me.x + me.w && me.x < p.x + PIPE && (me.y < p.mid - GAP / 2 || me.y + me.h > p.mid + GAP / 2)) g.over = true;
    });
  }

  function run(g, dt) {
    if (g.v || g.y < TRACK - PET_H) {
      g.v += 1100 * dt;
      g.y += g.v * dt;
      if (g.y >= TRACK - PET_H) { g.y = TRACK - PET_H; g.v = 0; }
    }
    const speed = Math.min(190, 130 + g.score * 2.5), me = body(g);
    g.wait -= dt;
    if (g.wait <= 0) {
      const size = g.score < 3 || g.rnd() < 0.5 ? 0 : 1, c = CACTI[size];
      g.things.push({ x: W, y: TRACK - c.h, w: c.w, h: c.h, size });
      g.wait = 1.3 + g.rnd() * 1.1;
    }
    g.things.forEach((c) => {
      c.x -= speed * dt;
      if (hits(me, { x: c.x + 5, y: c.y + 4, w: c.w - 10, h: c.h })) g.over = true;
    });
    if (g.things.length && g.things[0].x < -30) { g.things.shift(); g.score++; }
  }

  function belt(g, dt) {
    g.x += g.dir * 115 * dt;
    if (g.x <= -10) { g.x = -10; g.dir = 1; }
    if (g.x >= W - PET_W + 10) { g.x = W - PET_W + 10; g.dir = -1; }
    const speed = Math.min(175, 95 + g.score * 3), me = body(g);
    g.wait -= dt;
    if (g.wait <= 0 && g.things.length < 3) {
      const bad = g.t > 4 && g.rnd() < 0.3;
      g.things.push({ x: 4 + Math.floor(g.rnd() * (W - BELT_ITEM - 8)), y: TOP, w: BELT_ITEM, h: BELT_ITEM, bad, food: Math.floor(g.rnd() * 12) });
      g.wait = 1.7;
    }
    g.things = g.things.filter((f) => {
      f.y += speed * dt;
      if (hits(me, { x: f.x + 8, y: f.y + 8, w: 34, h: 34 })) {
        if (f.bad) g.lives--; else g.score++;
        return false;
      }
      if (f.y < BELT - 36) return true;
      if (!f.bad) g.lives--;
      return false;
    });
    if (g.lives <= 0) g.over = true;
  }

  return { LIST, W, TOP, GROUND, TRACK, BELT, GAP, PET_W, PET_H, create, tap, step, body };
})();
