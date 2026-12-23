// Run the app against a minimal mock of the Zepp OS 1.0 globals.
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const dir = __dirname + '/../apps/counter/', widgets = [];
const current = {}, app = { current };
const names = o => new Proxy({}, { get: (_, k) => k });
const ctx = { __$$hmAppManager$$__: { currentApp: app }, DeviceRuntimeCore: { App: o => o, Page: o => o },
  hmUI: { widget: names(), align: names(), prop: names(),
    createWidget(type, p) { const w = { type, p: { ...p }, setProperty(_, v) { Object.assign(this.p, v); } }; widgets.push(w); return w; } } };
vm.createContext(ctx);
for (const f of ['app.js', 'page/index.js']) vm.runInContext(fs.readFileSync(dir + f, 'utf8'), ctx);
current.module.build();
const [plus, reset] = widgets.filter(w => w.type === 'BUTTON'), label = widgets[1];
plus.p.click_func(); plus.p.click_func(); assert.equal(label.p.text, '2');
reset.p.click_func(); assert.equal(label.p.text, '0');
for (const { p } of widgets) assert(p.x >= 0 && p.x + p.w <= 192 && p.y + p.h <= 490);
console.log('counter app ok');
