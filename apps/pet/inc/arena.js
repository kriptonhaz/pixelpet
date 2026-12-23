      // Battles, the album and the evolution scene. They share one set of widgets
      // above the page, made once, and a faster timer. Included inside build().
      const BEAT = 60, DARK = 0x181c2e, PAPER = 0xfaf8e4, INK = 0x303048;
      const ELEM_COLOR = [0x9a7a58, 0x40a050, 0xe05430, 0x388cd8, 0x8a6a40, 0x6448a0, 0xc8a840, 0xd89018];
      const RARE_COLOR = [0x606878, 0x2f9a4a, 0x2f70d0, 0x9040c0, 0xd08000];
      const DANGER = ['Easy', 'Fair', 'Risky', 'DEADLY'];
      const FOE_AT = [64, 54], ME_AT = [2, 184], BTN = [[8, 342], [100, 342], [8, 392], [100, 392]];
      const today = () => { const d = new Date(Date.now()); return Math.floor((Date.now() - d.getTimezoneOffset() * 60000) / 86400000); };
      const formOf = () => Pet.formId(s.sp, s.form);
      const cut = (n, a, b) => Math.max(a, Math.min(b, n));

      function makeArena() {
        const box = () => wrap(hmUI.createWidget(hmUI.widget.FILL_RECT, { x: 191, y: 489, w: 1, h: 1, radius: 0, color: 0 }));
        const pic = (w, h) => wrap(img(192, 490, w, h, 'heart.png')), u = { all: [] };
        const keep = (kind, w) => { u.all.push([w, kind]); return w; };
        const rect = () => keep('rect', box()), image = (w, h) => keep('img', pic(w, h));
        const label = (y, h, size, color, x, w, align) => keep('text', wrap(text(y, h, size, color, x, w, align)));
        const LEFT = hmUI.align.LEFT, RIGHT = hmUI.align.RIGHT;
        u.back = rect();
        u.bg = image(192, 332);
        u.foe = image(128, 128); u.orn = image(64, 40);
        u.me = image(128, 128);
        u.fx = [image(20, 20), image(20, 20), image(20, 20), image(20, 20), image(20, 20)];
        u.dmg = label(0, 34, 26, 0xc81828);
        const bar = (x, y, w) => ({ x, y, w, plate: rect(), name: label(y + 2, 18, 14, INK, x + 7, w - 46, LEFT),
          lv: label(y + 2, 18, 13, INK, x + w - 45, 38, RIGHT), rail: rect(), fill: rect() });
        u.high = bar(30, 27, 132); u.own = bar(90, 188, 98);
        u.low = rect();
        u.paper = rect();
        u.msg = keep('text', wrap(hmUI.createWidget(hmUI.widget.TEXT, { x: 18, y: 342, w: 156, h: 80, text: '', text_size: 18, color: INK,
          align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V, text_style: hmUI.text_style.WRAP })));
        // The band draws a row about 1.41 times as high as its text size: 16 leaves room for long lists.
        u.list = keep('text', wrap(hmUI.createWidget(hmUI.widget.TEXT, { x: 14, y: 210, w: 164, h: 118, text: '', text_size: 16, color: INK,
          align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V, text_style: hmUI.text_style.WRAP })));
        u.tag = rect(); u.rare = label(200, 24, 16, 0xffffff, 24, 144);
        u.grid = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(() => image(64, 64));
        u.day = [0, 1, 2].map(() => keep('text', wrap(hmUI.createWidget(hmUI.widget.TEXT, { x: 0, y: 136, w: 64, h: 44, text: '', text_size: 15, color: 0xffffff,
          align_h: hmUI.align.CENTER_H, align_v: hmUI.align.TOP, text_style: hmUI.text_style.WRAP }))));
        u.head = label(18, 30, 21, 0xffffff);
        u.sub = label(48, 22, 15, 0xffe08a);
        u.foot = label(282, 26, 18, 0xffffff);
        u.hint = label(308, 22, 14, 0xb0b8d0);
        u.btn = BTN.map((p) => ({ plate: rect(), name: label(p[1] + 4, 24, 16, 0xffffff, p[0], 84), sub: label(p[1] + 25, 16, 12, 0xe8ecff, p[0], 84) }));
        u.btn.forEach((b, i) => [b.plate, b.name, b.sub].forEach((w) => w.ui.addEventListener(hmUI.event.CLICK_UP, () => press(i))));
        u.grid.forEach((w, i) => w.ui.addEventListener(hmUI.event.CLICK_UP, () => { if (arena && arena.cell) arena.cell(i); }));
        [u.paper, u.msg, u.list, u.bg, u.foe, u.me].forEach((w) => w.ui.addEventListener(hmUI.event.CLICK_DOWN, () => { if (arena) arena.hurry = true; }));
        return u;
      }

      function press(i) {
        const a = arena, b = a && a.menu && a.menu[i];
        if (!b || !b.fn || a.q.length) return;
        buzz();
        a.lit = Date.now();
        a.next = b.fn;                                      // runs in the timer, never inside a touch
      }

      function openArena() {
        menu = null; act = null; note = null;
        if (loop !== null) timer.stopTimer(loop);
        if (!arenaUi) arenaUi = makeArena();
        arena = { q: [], i: 0, menu: null, cell: null, next: null, hurry: false, done: false, lit: Date.now(), night: Pet.isDark(minute()) };
        try { hmSetting.setBrightScreenCancel(); } catch (e) {}
        try { hmSetting.setBrightScreen(600); } catch (e) {}
        rectAt(arenaUi.back, 0, 0, 192, 490, DARK);
        loop = timer.createTimer(BEAT, BEAT, arenaTick);
      }

      function arenaTick() {
        const a = arena;
        if (a.next) { const f = a.next; a.next = null; f(); }
        else if (a.q.length) {
          const h = a.q[0];
          if (a.hurry && h.skip && a.i > 4) a.i = h.n;      // a tap turns the page
          a.hurry = false;
          if (a.i < h.n) h.f(a.i, h.n);
          if (++a.i >= h.n) { a.q.shift(); a.i = 0; }
        } else if (a.done) return closeArena();
        else if (Date.now() - a.lit > 120000) { s.foe = null; if (a.idle) a.idle(); return closeArena(); }   // nobody there: it wanders off
        refresh();
      }

      function closeArena() {
        const why = arena.say;
        timer.stopTimer(loop);
        loop = null;
        arena = null;
        put(arenaUi.msg, { x: 18, y: 342, w: 156, h: 80 });
        arenaUi.all.forEach((x) => park(x[0], x[1]));
        try { hmSetting.setBrightScreenCancel(); } catch (e) {}
        try { hmSetting.setBrightScreen(60); } catch (e) {}
        if (why) say(why, 14);
        askSong();
        Wild.tread(s, steps(), today(), true);              // steps taken meanwhile bring no new monster
        persist();
        resume();
      }

      const add = (n, f, skip) => arena.q.push({ n, f: f || (() => {}), skip });
      const once = (f) => add(1, f);
      function rectAt(w, x, y, ww, h, color, radius) { show(w, true); put(w, { x: Math.round(x), y: Math.round(y), w: Math.max(1, Math.round(ww)), h, radius: radius || 0, color }); }
      function imgAt(w, x, y, ww, h, src) { show(w, true); put(w, { x: Math.round(x), y: Math.round(y), w: ww, h, src }); }
      function write(w, t) { show(w, true); put(w, { text: t }); }
      const hide = (list) => list.forEach((x) => { if (x[1] === 'text') put(x[0], { text: '' }); show(x[0], false); });

      function buttons(list) {
        arena.menu = list;
        arenaUi.btn.forEach((b, i) => {
          const it = list && list[i];
          if (!it) return hide([[b.plate, 'rect'], [b.name, 'text'], [b.sub, 'text']]);
          rectAt(b.plate, BTN[i][0], BTN[i][1], 84, 44, it.color, 12);
          put(b.name, { x: BTN[i][0], y: BTN[i][1] + (it.sub ? 4 : 10), w: 84, h: 24, text: it.name });
          show(b.name, true); write(b.sub, it.sub || '');
        });
      }
      // A message in the box under the scene, or on the scene when high.
      function paper(t) {
        const u = arenaUi;
        hide([[u.list, 'text']]);
        if (t === null) return hide([[u.paper, 'rect'], [u.msg, 'text']]);
        buttons(null);
        rectAt(u.paper, 10, 340, 172, 84, PAPER, 12);
        write(u.msg, t);
      }
      const tell = (t, n) => add(n || 20, (i) => { if (!i) paper(t); }, true);

      function drawBar(b, name, lv, part, xp) {
        rectAt(b.plate, b.x, b.y, b.w, xp === undefined ? 32 : 36, PAPER, 6);
        write(b.name, name); write(b.lv, 'Lv ' + lv);
        rectAt(b.rail, b.x + 7, b.y + 21, b.w - 14, 7, INK, 3);
        const color = part > 0.5 ? 0x3cc058 : part > 0.25 ? 0xf0b020 : 0xe03838;
        if (part > 0) rectAt(b.fill, b.x + 8, b.y + 22, Math.max(2, (b.w - 16) * part), 5, color, 2); else show(b.fill, false);
      }
      function foeAt(x, y) {
        const a = arena, f = a.foe;
        imgAt(arenaUi.foe, x, y, 128, 128, Wild.image(f));
        if (f.o >= 0) imgAt(arenaUi.orn, x + TOPS[f.b * 8 + f.e][0] * 2 - 32, Math.max(0, y + TOPS[f.b * 8 + f.e][1] * 2 - 36), 64, 40, 'o' + f.o + '.png'); else show(arenaUi.orn, false);
      }
      function foeShown(on) { show(arenaUi.foe, on); if (arena.foe.o >= 0) show(arenaUi.orn, on); }
      const meAt = (x, y) => imgAt(arenaUi.me, x, y, 128, 128, 'p' + Pet.formId(s.sp, s.seen) + '.png');   // a new form waits for its scene

      // --- who is there ---
      function openWild() {
        openArena();
        tellPet('battle');
        buzz(STRONG);
        arena.next = () => meet(s.boss === 1);
      }
      function meet(boss) {
        const a = arena, u = arenaUi, night = a.night;
        a.foe = boss ? Wild.bossOf(s) : Wild.meet(s, { night, steps: steps(), day: today() });
        persist(600000);
        const f = a.foe, d = Wild.danger(s, f, night), wx = s.wx || 1;
        imgAt(u.bg, 0, 0, 192, 332, 'f' + wx + (night ? 'n' : 'd') + '.png');
        rectAt(u.low, 0, 332, 192, 158, DARK);
        show(u.me, false);
        [u.own.plate, u.own.rail, u.own.fill].forEach((w) => show(w, false));
        [u.own.name, u.own.lv].forEach((w) => put(w, { text: '' }));
        buttons(null);
        add(10, (i, n) => { const t = 1 - (i + 1) / n; foeAt(FOE_AT[0] + 128 * t * t, FOE_AT[1]); if (!i) buzz(f.r >= 2 ? TURN_NOW : LIGHT); });
        once(() => {
          drawBar(u.high, Wild.name(f), f.l, 1);
          rectAt(u.paper, 10, 192, 172, 132, PAPER, 12);
          rectAt(u.tag, 24, 200, 144, 24, boss ? 0xc02838 : RARE_COLOR[f.r], 8);
          put(u.list, { x: 14, y: 226, w: 164, h: 96 });
          write(u.list, (f.t ? Wild.TRAIT[f.t] + ' ' : '') + Wild.ELEM[Wild.elem(f)].toLowerCase() + ' type\nDanger: ' + DANGER[d] +
            '\nHP ' + s.name + ' ' + Math.max(1, Math.round(100 - s.hurt)) + '%\nLose = ' + s.name + ' dies');
          write(u.rare, boss ? 'WEEKLY BOSS' : Wild.RARITY[f.r]);
          buttons([{ name: 'Fight', color: 0xd05838, fn: () => fight() }, { name: 'Run', color: 0x606880, fn: () => { untag(); run(); } }]);
        });
      }
      const untag = () => hide([[arenaUi.tag, 'rect'], [arenaUi.rare, 'text']]);

      // --- the fight ---
      function fight() {
        const a = arena, u = arenaUi;
        a.b = Wild.begin(s, a.foe);
        a.lv = s.lv;
        a.shownHp = a.b.hp; a.shownFoe = a.b.fhp;
        untag(); paper(null); buttons(null);
        put(u.msg, { x: 18, y: 342, w: 156, h: 80 });
        add(10, (i, n) => { const t = 1 - (i + 1) / n; meAt(ME_AT[0], ME_AT[1] + 148 * t * t); });   // rises from behind the lower panel
        once(() => { drawBars(); buzz(STRONG); });
        tell((a.foe.boss ? 'Boss ' : 'Wild ') + Wild.name(a.foe) + ' attacks!');
        once(ask);
      }
      function drawBars() {
        const a = arena;
        drawBar(arenaUi.high, Wild.name(a.foe), a.foe.l, a.shownFoe / a.b.top);
        drawBar(arenaUi.own, s.name, a.b.was || s.lv, a.shownHp / a.b.max, 0);
      }
      function ask() {
        paper(null);
        const low = arena.b.hp < arena.b.max * 0.35, ks = Wild.skills(s);
        const list = ks.map((k, i) => {
          if (!k) return { name: '???', sub: i === 1 ? 'Level 12' : 'Level 16', color: 0x343a54 };
          const n = Wild.left(arena.b, k);
          return { name: k.name, sub: n >= 0 ? n + ' left' : k.does || (k.e ? Wild.ELEM[k.e].toLowerCase() : ''), color: n === 0 ? 0x343a54 : ELEM_COLOR[k.e], fn: n === 0 ? null : () => round(i) };
        });
        list.push({ name: 'Run', sub: low ? 'in danger!' : '', color: low ? 0xd02840 : 0x606880, fn: run });
        buttons(list);
      }
      function run() {
        if (!arena.foe.boss) s.foe = null;
        persist(600000);
        tell('Got away safely!', 16);
        arena.done = true;
      }
      function round(k) {
        const a = arena, b = a.b, ev = Wild.turn(s, b, k, a.night, Date.now());
        persist(600000);                                    // what happened is saved before it is shown
        ev.forEach((e) => blow(e));
        if (b.end === 'win') won(); else if (b.end === 'lose') lost(); else once(ask);
      }
      function blow(e) {
        const mine = e.by === 'me', a = arena, u = arenaUi;
        tell((mine ? s.name : Wild.name(a.foe)) + ' used ' + e.name + '!', 14);
        if (e.does === 'heal' || e.does === 'guard' || e.does === 'blind') {   // no attack: sparks around the one it touches
          const c = e.does === 'blind' ? [118, 108] : [56, 236];
          add(16, (i, n) => { if (!i) buzz(); u.fx.forEach((w, j) => { if (i < n - 1) imgAt(w, c[0] + Math.cos(i / 4 + j * 1.26) * 48, c[1] + Math.sin(i / 4 + j * 1.26) * 38, 20, 20, 'fx' + e.e + '.png'); else show(w, false); }); });
          if (e.heal !== undefined) gainHp(e);
          return tell(e.does === 'heal' ? (e.heal ? s.name + ' feels better!' : 'Already full of health') : e.does === 'guard' ? s.name + ' braces itself' : Wild.name(a.foe) + ' can\'t see well!', 14);
        }
        if (e.e === 0) {                                    // runs into the other
          add(4, (i) => mine ? meAt(ME_AT[0] + [0, 14, 30, 44][i], ME_AT[1] - [0, 6, 14, 22][i]) : foeAt(FOE_AT[0] - [0, 14, 30, 44][i], FOE_AT[1] + [0, 6, 14, 22][i]));
        } else {
          const from = mine ? [70, 226] : [118, 118], to = mine ? [118, 108] : [56, 240];
          add(16, (i, n) => u.fx.forEach((w, j) => {
            const t = i / 9 - j * 0.16, on = t >= 0 && t <= 1 && i < n - 1;
            if (on) imgAt(w, from[0] + (to[0] - from[0]) * t + (j % 3 - 1) * 14, from[1] + (to[1] - from[1]) * t - Math.sin(t * 3.14) * 30 + (j % 2) * 12, 20, 20, 'fx' + e.e + '.png');
            else show(w, false);
          }));
        }
        if (e.miss) tell('It missed!', 14);
        else {
          let from0 = 0;
          add(12, (i, n) => {
            if (!i) { buzz(e.crit || !mine ? STRONG : LIGHT); put(u.dmg, { x: mine ? 78 : 16, y: mine ? 84 : 214, w: 100, h: 34 }); write(u.dmg, '-' + e.dmg); }
            const on = i >= 8 || i % 4 < 2;
            if (mine) foeShown(on); else show(u.me, on);
            if (!i) from0 = mine ? a.shownFoe : a.shownHp;
            const v = from0 + (e.left - from0) * Math.min(1, (i + 1) / 8);
            if (mine) a.shownFoe = v; else a.shownHp = v;
            if (i % 2 || i === n - 1) drawBars();
            if (i === n - 1) put(u.dmg, { text: '' });
          });
        }
        if (e.e === 0) add(4, (i) => { const k = [30, 18, 8, 0][i]; if (mine) meAt(ME_AT[0] + k, ME_AT[1] - k / 2); else foeAt(FOE_AT[0] - k, FOE_AT[1] + k / 2); });
        if (e.heal) { gainHp(e); tell(s.name + ' stole some health', 14); }
        if (e.blocked) tell('Blocked most of it!', 14);
        if (!e.miss && e.crit) tell('Critical hit!', 14);
        if (!e.miss && e.eff > 1) tell('Super effective!', 14);
        if (!e.miss && e.eff < 1) tell('Not very effective...', 14);
      }
      function gainHp(e) {
        let was = 0;
        add(10, (i, n) => { if (!i) was = arena.shownHp; arena.shownHp = was + (e.mine - was) * (i + 1) / n; if (i % 2) drawBars(); });
      }
      function won() {
        const a = arena, b = a.b;
        add(8, (i) => foeShown(i % 2 === 0 && i < 7));
        once(() => foeShown(false));
        tell(Wild.name(a.foe) + ' fainted!', 18);
        tell(s.name + ' gained ' + b.xp + ' XP', 18);
        if (s.lv > b.was) {
          once(() => { b.was = s.lv; drawBars(); buzz(STRONG); });
          add(10, (i) => meAt(ME_AT[0], ME_AT[1] - [0, 8, 14, 8, 0][i % 5]));
          tell('Level up! ' + s.name + ' is now level ' + s.lv, 26);
        }
        tell((a.foe.boss ? 'Boss defeated! ' : '') + 'Added to the album', 20);
        if (b.egg >= 0) tell('Found ' + eggName(b.egg) + '!', 26); else if (b.egg === -1) tell('An egg! But your bag is full', 26);
        a.done = true;
      }
      function lost() {
        const u = arenaUi;
        once(() => { buzz(STRONG); drawBars(); });
        add(16, (i) => show(u.me, i < 12 && i % 4 < 2));
        tell(s.name + ' fell in battle...', 30);
        once(() => { show(u.own.plate, false); [u.own.rail, u.own.fill].forEach((w) => show(w, false)); put(u.own.name, { text: '' }); put(u.own.lv, { text: '' });
          imgAt(u.me, ME_AT[0], ME_AT[1], 128, 128, 'grave.png'); buzz(STRONG); });
        tell('Goodbye, ' + s.name + '. Raise a new pet.', 50);
        arena.done = true;
      }

      // --- a new skill: with three known, one has to go for good ---
      function openLearn() {
        const l = Wild.lesson(s);
        openArena();
        arena.idle = () => { learnOff = true; };            // asked again next time the app opens
        buzz(STRONG);
        arena.next = () => offer(l);
      }
      function offer(l) {
        const u = arenaUi, k = l.skill, free = s.moves.length < 3;
        rectAt(u.back, 0, 0, 192, 490, 0x182c5c);
        imgAt(u.me, 32, 72, 128, 128, 'p' + formOf() + '.png');
        rectAt(u.paper, 10, 206, 172, 126, PAPER, 12);
        put(u.head, { x: 0, y: 30, w: 192, h: 30, text: 'New skill!' }); show(u.head, true);
        put(u.list, { x: 14, y: 208, w: 164, h: 122 });
        const about = '\n' + (k.e ? Wild.ELEM[k.e] + ' type' : 'Normal type') + '\n' + k.about;
        const end = (t) => { write(u.list, t); buttons(null); add(34, null, true); arena.done = true; };
        const settle = (slot, t) => { Wild.learn(s, l, slot); persist(600000); buzz(STRONG); end(t); };
        if (free) return settle(s.moves.length, s.name + ' learned ' + k.name + '!' + about);
        write(u.list, 'Learn ' + k.name + '?' + about + '\nForget which one?');
        const sure = (slot, t, after) => {
          write(u.list, t);
          buttons([{ name: 'Yes', color: 0xd05838, fn: () => settle(slot, after) }, { name: 'No', color: 0x606880, fn: () => offer(l) }]);
        };
        const list = Wild.skills(s).map((m, i) => Wild.mayForget(s, l, i)
          ? { name: m.name, sub: m.does || Wild.ELEM[m.e].toLowerCase(), color: ELEM_COLOR[m.e], fn: () => sure(i, 'Forget ' + m.name + ' for good and learn ' + k.name + '?', s.name + ' forgot ' + m.name + ' and learned ' + k.name + '!') }
          : { name: m.name, sub: 'only attack', color: 0x343a54 });
        list.push({ name: 'Skip', color: 0x606880, fn: () => sure(-1, 'Give up on ' + k.name + ' for good?', s.name + ' did not learn ' + k.name) });
        buttons(list);
      }

      // --- album: a page per species, one of night forms, then a page per wild kind ---
      function openAlbum() {
        openArena();
        arena.page = s.stage ? s.sp : 0;
        arena.next = paintAlbum;
      }
      function paintAlbum() {
        const a = arena, u = arenaUi, wild = a.page > 8, row = wild ? a.page - 9 : a.page, book = wild ? s.dw : s.df, n = a.page > 7 ? 8 : 9, base = wild ? row * 8 : row * 9;
        let have = 0;
        const total = (s.df + s.dw).split('').filter((c) => c === '2').length;
        for (let i = 0; i < 9; i++) {
          const v = i < n ? Number(book[base + i]) : -1;
          if (v === 2) have++;
          if (v < 0) show(u.grid[i], false);
          else imgAt(u.grid[i], i % 3 * 64, 80 + Math.floor(i / 3) * 66, 64, 64, v === 0 ? 'unk.png' : wild ? 'n' + row + i + '.png' : 'g' + (base + i) + '.png');
        }
        put(u.head, { x: 0, y: 18, w: 192, h: 30, text: wild ? 'Wild ' + (row + 1) : row === 8 ? 'Night' : Pet.SPECIES[row].name }); show(u.head, true);
        write(u.sub, have + '/' + n + '   all ' + total + '/144');
        write(u.foot, 'Pet Album'); write(u.hint, '');
        const go = (d) => () => { a.page = (a.page + d + 17) % 17; paintAlbum(); };
        a.cell = (i) => {
          if (i >= n) return;
          const v = Number(book[base + i]);
          put(u.foot, { text: v === 0 ? '???' : wild ? Wild.kindName(row, i) : Pet.FORMS[base + i] });
          put(u.hint, { text: ['', 'Met', 'Collected'][v] });
        };
        buttons([{ name: 'Back', color: 0x505a80, fn: go(-1) }, { name: 'Next', color: 0x505a80, fn: go(1) }, null, { name: 'Close', color: 0x803848, fn: () => { a.done = true; } }]);
      }

      // --- status, quests, past pets, eggs, about: one text sheet, maybe a picture ---
      const eggName = (sp) => ['a common', 'an uncommon', 'a rare', 'a legendary'][Pet.SPECIES[sp].rar] + ' egg';
      const CLOSE_IT = { name: 'Close', color: 0x803848, fn: () => { arena.done = true; } };
      function sheetOf(title, sub, src, lines, list) {
        const u = arenaUi, y = src ? 206 : 80;
        u.grid.forEach((w) => show(w, false));
        show(u.tag, false);
        put(u.head, { x: 0, y: 18, w: 192, h: 30, text: title }); show(u.head, true);
        write(u.sub, sub);
        if (src) imgAt(u.me, 32, 74, 128, 128, src); else show(u.me, false);
        rectAt(u.paper, 10, y, 172, 332 - y, PAPER, 12);
        put(u.list, { x: 14, y: y + 2, w: 164, h: 328 - y }); write(u.list, lines.join('\n'));
        buttons(list);
      }
      const visit = (paint) => () => { openArena(); arena.next = paint; };
      const openStatus = visit(() => status());
      function status() {
        if (s.stage === 0) return sheetOf('Egg', '', 'egg' + Pet.SPECIES[s.sp].rar + '_0.png', ['Not hatched yet', 'Tap it to warm it'], [null, CLOSE_IT]);
        const top = s.lv >= 50, e = Wild.ELEM[Wild.petElem(s)];
        sheetOf(s.name, Pet.FORMS[formOf()] + ' Lv ' + s.lv, s.died ? 'grave.png' : 'p' + formOf() + '.png',
          [e + ' type', s.night ? 'Night pet' : 'Day pet', top ? 'Top level' : 'XP ' + s.xp + ' / ' + Pet.xpFor(s.lv), 'HP ' + (s.died ? 0 : Math.max(1, Math.round(100 - s.hurt))) + '%', Wild.count(s.wins, 'win')],
          [{ name: 'Skills', color: 0x505a80, fn: skillSheet }, CLOSE_IT]);
      }
      function skillSheet() {
        const lines = [];
        Wild.skills(s).forEach((k) => { if (k) lines.push(k.name + (k.e ? ' (' + Wild.ELEM[k.e].toLowerCase() + ')' : ''), k.about, ''); });
        lines.pop();
        sheetOf('Skills', s.moves.length + ' of 3', '', lines, [{ name: 'Back', color: 0x505a80, fn: status }, CLOSE_IT]);
      }
      const openQuests = visit(() => {
        const lines = [];
        s.task.list.forEach((t) => lines.push(Wild.questText(t), t.d ? 'DONE' : t.p + ' / ' + t.n, ''));
        lines.push('All 3: egg chance');
        sheetOf('Quests', 'New ones every day', '', lines, [null, CLOSE_IT]);
      });
      // What is coming, three days at a time, and what today means for the pet.
      const openWeather = visit(() => { readSky(); skyPage(0); });
      function skyPage(from) {
        const u = arenaUi, three = days.slice(from, from + 3), left = (192 - three.length * 64) / 2, w = Pet.WEATHER[s.wx], lines = ['Today'];
        const el = Wild.elements(s, arena.night, today());
        let top = 1;
        for (let e = 2; e < el.length; e++) if (el[e] > el[top]) top = e;
        if (!s.wx) lines[0] = 'No phone data yet';
        else if (s.stage && !s.died) lines.push(Pet.enjoys(s) ? s.name + ' loves ' + w.name.toLowerCase() + '!' : w.risk >= 2 ? 'Easy to fall ill' : 'Fine for ' + s.name);
        lines.push('More ' + Wild.ELEM[top].toLowerCase() + ' monsters');
        if (sunset) lines.push('Sunset ' + sunset);
        sheetOf('Forecast', [now && 'Now ' + now, city].filter(Boolean).join('  '), '', lines,
          days.length > 3 ? [{ name: 'Next', color: 0x505a80, fn: () => skyPage(from + 3 < days.length ? from + 3 : 0) }, CLOSE_IT] : [null, CLOSE_IT]);
        rectAt(u.paper, 10, 212, 172, 116, PAPER, 12);
        put(u.list, { x: 14, y: 214, w: 164, h: 112 });
        [0, 1, 2].forEach((i) => {
          const d = three[i];
          if (!d) { put(u.day[i], { text: '' }); return show(u.day[i], false); }
          imgAt(u.grid[i], left + i * 64 + 4, 80, 56, 56, 'b_w' + (d.k ? Pet.heat(d.k, d.high) : Pet.weather(d.index, d.high)) + '.png');
          put(u.day[i], { x: left + i * 64, y: 140, w: 64, h: 44, text: (from + i ? ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][(today() + from + i + 4) % 7] : 'Today') + '\n' + d.low + '/' + d.high + '°' });
          show(u.day[i], true);
        });
      }
      const openHall = visit(() => hallPage(0));
      function hallPage(i) {
        const n = s.hall.length, h = s.hall[n - 1 - i];     // newest first
        if (!h) return sheetOf('Hall of Fame', '', '', ['Nobody here yet.', '', 'Pets you have raised', 'are remembered here.'], [null, CLOSE_IT]);
        const age = h.h < 24 ? h.h + ' h' : Math.floor(h.h / 24) + ' d', go = (d) => () => hallPage((i + d + n) % n);
        sheetOf('Hall of Fame', (i + 1) + ' / ' + n, 'p' + h.f + '.png', [h.n, Pet.FORMS[h.f] + ' Lv ' + h.l, 'Lived ' + age, Wild.count(h.w, 'win'), h.by === '' ? 'Set free' : h.by === '-' ? 'Died of neglect' : 'Fell to ' + h.by],
          n > 1 ? [{ name: 'Back', color: 0x505a80, fn: go(-1) }, { name: 'Next', color: 0x505a80, fn: go(1) }, null, CLOSE_IT] : [null, CLOSE_IT]);
      }
      const openAbout = visit(() => sheetOf('PixelPet', 'Version ' + VERSION, s.stage && !s.died ? 'p' + formOf() + '.png' : 'egg3_0.png',
        ['Made by', 'kriptonhaz', '', 'For Smart Band 7'], [null, CLOSE_IT]));

      // The collection. hatching: this life is over, the marked egg comes next.
      const openEggs = visit(() => eggPage(false));
      const openHatch = visit(() => eggPage(true));
      function eggPage(hatching) {
        const u = arenaUi, a = arena, all = [-1].concat(s.eggs);
        if (s.pick >= all.length) s.pick = 0;
        write(u.head, hatching ? 'Next egg' : 'Eggs'); put(u.head, { x: 0, y: 18, w: 192, h: 30 });
        write(u.sub, s.eggs.length + ' / ' + Pet.EGGS + ' in the bag');
        u.grid.forEach((w, i) => { if (i < all.length) imgAt(w, i % 3 * 64, 80 + Math.floor(i / 3) * 66, 64, 64, i ? 'h' + Pet.SPECIES[all[i]].rar + '.png' : 'unk.png'); else show(w, false); });
        rectAt(u.tag, s.pick % 3 * 64 + 2, 80 + Math.floor(s.pick / 3) * 66, 60, 64, 0x3c64b0, 12);
        write(u.foot, s.pick ? eggName(all[s.pick]).replace(/^an? /, '').replace(/^./, (c) => c.toUpperCase()) : 'Surprise egg');
        write(u.hint, hatching ? 'Born now: ' + (Pet.isDark(minute() + 3) ? 'night' : 'day') + ' pet' : 'Up next');
        a.cell = (i) => { if (i < all.length && !a.q.length) { s.pick = i; buzz(); eggPage(hatching); } };
        buttons(hatching ? [{ name: 'Hatch', color: 0x2f9a4a, fn: () => bequeath() }, { name: 'Cancel', color: 0x606880, fn: () => { a.done = true; } }]
          : [null, { name: 'Close', color: 0x803848, fn: () => { persist(); a.done = true; } }]);
      }
      // A fallen pet can pass on one skill.
      const legacy = () => s.died ? s.moves.filter((m) => m > 0) : [];
      function bequeath() {
        const old = legacy(), done = (id) => () => { newEgg(s.pick, id); arena.done = true; };
        arena.cell = null;
        if (!old.length) return done(0)();
        [arenaUi.foot, arenaUi.hint].forEach((w) => put(w, { text: '' }));
        const list = [0, 1].map((i) => old[i] ? { name: Wild.SKILLS[old[i]].name, sub: 'pass on', color: ELEM_COLOR[Wild.SKILLS[old[i]].e], fn: done(old[i]) } : null);
        sheetOf('Legacy', s.name + ' lives on', 'grave.png', [s.name + ' can pass one', 'skill to the next pet.', 'Which one?'],
          list.concat([old[2] ? { name: Wild.SKILLS[old[2]].name, sub: 'pass on', color: ELEM_COLOR[Wild.SKILLS[old[2]].e], fn: done(old[2]) } : null, { name: 'None', color: 0x606880, fn: done(0) }]));
      }

      // --- evolution ---
      function openEvolve() {
        const from = Pet.formId(s.sp, s.seen), to = formOf(), name = s.name;
        openArena();
        s.seen = s.form;
        persist(600000);
        const w = arenaUi, at = (src) => imgAt(w.me, 32, 150, 128, 128, src), sky_ = (c) => rectAt(w.back, 0, 0, 192, 490, c);
        const spark = (i) => w.fx.forEach((x, j) => imgAt(x, 20 + (j * 67 + 11) % 140, 262 - (i * 9 + j * 53) % 130, 20, 20, 'fx' + (j % 2 ? 0 : 6) + '.png'));
        add(18, (i) => { if (!i) { sky_(0x101430); at('p' + from + '.png'); write(w.foot, 'What?'); buzz(); } });
        add(24, (i) => { if (!i) write(w.foot, name + ' is evolving!'); at((i >> 2) % 2 ? 'x' + from + '.png' : 'p' + from + '.png'); spark(i); });
        let turn = 0, left = 7, len = 7;
        add(60, (i) => { if (--left <= 0) { turn = 1 - turn; len = Math.max(1, len - 1); left = len; } at('x' + (turn ? to : from) + '.png'); spark(i + 24); if (i % 10 === 0) buzz(); });
        add(8, (i) => { if (!i) { w.fx.forEach((x) => show(x, false)); put(w.foot, { text: '' }); at('x' + to + '.png'); buzz(STRONG); } sky_([0x808898, 0xc0c8d8, 0xffffff, 0xffffff, 0xffffff, 0xc0c8e0, 0x7080a0, 0x304468][i]); });
        add(60, (i) => {
          if (!i) { sky_(0x182c5c); at('p' + to + '.png'); put(w.head, { x: 0, y: 92, w: 192, h: 30, text: 'Congratulations!' }); show(w.head, true); write(w.foot, name + ' became'); write(w.hint, Pet.FORMS[to] + '!'); }
          spark(i);
        }, true);
        arena.done = true;
      }
