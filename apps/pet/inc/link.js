// Messages between this app and a phone or computer, through the band's own
// channel for mini apps. Text is wrapped in "PP1|...~" and searched for in the
// bytes, so it does not matter what headers the system adds around it.
const Link = (() => {
  let handler = null, count = 0, error = '', last = '', open = false;

  // Frame of the Zepp OS mini app protocol: kind 1 = hello, 4 = data.
  function frame(appId, kind, text) {
    const out = new Uint8Array(16 + text.length), put = (at, v, n) => { for (let i = 0; i < n; i++) { out[at + i] = v % 256; v = Math.floor(v / 256); } };
    out[0] = 1; out[1] = 1;
    put(2, kind, 2); put(4, 20, 2); put(6, 0, 2); put(8, appId, 4); put(12, 0, 4);
    for (let i = 0; i < text.length; i++) out[16 + i] = text.charCodeAt(i);
    return out;
  }

  function find(bytes) {
    let s = '';
    for (let i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
    const a = s.indexOf('PP1|'), b = s.indexOf('~', a);
    return a >= 0 && b > a ? letters(s.slice(a + 4, b)) : null;
  }

  // Song titles arrive as UTF-8, one character per byte.
  function letters(s) {
    let out = '';
    for (let i = 0; i < s.length;) {
      const c = s.charCodeAt(i++), more = c < 0xC0 ? 0 : c < 0xE0 ? 1 : c < 0xF0 ? 2 : 3;
      let v = more ? c & (0x3F >> more) : c;
      for (let k = 0; k < more; k++) v = v * 64 + (s.charCodeAt(i++) & 0x3F);
      out += v > 0xFFFF || v !== v ? '?' : String.fromCharCode(v);
    }
    return out;
  }

  function send(appId, kind, text) {
    try { const f = frame(appId, kind, text); hmBle.send(f.buffer, f.length); return true; } catch (e) { error = 'send ' + e; return false; }
  }

  function start(appId, onText) {
    handler = onText;
    if (!open) {
      try {
        hmBle.createConnect((index, data, size) => {
          count++;
          try {
            const bytes = new Uint8Array(data), text = find(bytes);
            last = '';
            for (let i = 0; i < Math.min(bytes.length, 20); i++) last += (bytes[i] < 16 ? '0' : '') + bytes[i].toString(16);
            if (text !== null && handler) handler(text);
          } catch (e) { error = 'rx ' + e; }
        });
        open = true;
      } catch (e) { error = 'open ' + e; }
    }
    return send(appId, 1, String.fromCharCode(appId % 256));
  }

  function stop() {
    handler = null;
    if (open) { open = false; try { hmBle.disConnect(); } catch (e) {} }
  }

  return { start, stop, send, find, frame, state: () => ({ count, error, last, open }) };
})();
