"""Package apps/<name> into dist/<name>.bin for the Smart Band 7."""
import json
import re
import runpy
import struct
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent


def tga(w, h, rgba, rle=True):
    """Encode RGBA tuples (max 256 colours) as the band's paletted TGA."""
    index = {}
    px = [index.setdefault(c, len(index)) for c in rgba]
    assert len(px) == w * h and len(index) <= 256
    pal = b"".join(bytes((b, g, r, a)) for r, g, b, a in index)
    pal += b"\0\0\0\xff" * (256 - len(index))
    head = struct.pack("<BBBHHBHHHHBB", 46, 1, 9 if rle else 1, 0, 256, 32, 0, 0, w, h, 8, 32)
    head += b"SOMH" + struct.pack("<H", w) + bytes(40) + pal
    if not rle:
        return head + bytes(px)
    out = bytearray()
    for y in range(h):  # packets never cross a row
        row, x = px[y * w:(y + 1) * w], 0
        while x < w:
            n = 1
            while x + n < w and n < 128 and row[x + n] == row[x]:
                n += 1
            out += bytes((127 + n, row[x]))
            x += n
    return head + bytes(out)


def icon(size=100):
    """Blue disc with a white plus, as the band's paletted TGA (served as .png)."""
    ss, c, r = 4, size / 2, size / 2 - 2
    bg, fg = (10, 108, 255), (255, 255, 255)
    palette, index, pixels = [], {}, bytearray()
    for y in range(size):
        for x in range(size):
            disc = plus = 0
            for i in range(ss * ss):
                dx = abs(x + (i % ss + .5) / ss - c)
                dy = abs(y + (i // ss + .5) / ss - c)
                if dx * dx + dy * dy <= r * r:
                    disc += 1
                    plus += (dx < 5 and dy < 25) or (dy < 5 and dx < 25)
            t = plus / disc if disc else 0
            rgb = [round(b + (f - b) * t) for b, f in zip(bg, fg)] if disc else [0, 0, 0]
            entry = bytes((rgb[2], rgb[1], rgb[0], round(255 * disc / ss ** 2)))
            if entry not in index:
                index[entry] = len(palette)
                palette.append(entry)
            pixels.append(index[entry])
    assert len(palette) <= 256
    palette += [b"\0\0\0\xff"] * (256 - len(palette))
    head = struct.pack("<BBBHHBHHHHBB", 46, 1, 1, 0, 256, 32, 0, 0, size, size, 8, 32)
    return head + b"SOMH" + struct.pack("<H", size) + bytes(40) + b"".join(palette) + bytes(pixels)


def source(js):
    """Read a script, expanding lines of the form: // @include ../inc/file.js"""
    text = re.sub(r"^[ \t]*// @include (\S+)$",
                  lambda m: (js.parent / m.group(1)).read_text(), js.read_text(), flags=re.M)
    return re.sub(r"^[ \t]*(//.*)?\n|^[ \t]+", "", text, flags=re.M)   # no comment lines or indents on the band


def build(name):
    src = ROOT / "apps" / name
    meta = json.loads((src / "app.json").read_text())
    meta["packageInfo"] = {"mode": "preview", "timeStamp": int(time.time()),
                           "expiredTime": 157680000, "zpm": "2.6.6"}
    out = ROOT / "dist" / f"{name}.bin"
    out.parent.mkdir(exist_ok=True)
    art = src / "sprites.py"                                 # may also write a table the scripts include
    images = runpy.run_path(str(art))["images"]() if art.exists() else {}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("app.json", json.dumps(meta, indent=2))
        for js in [src / "app.js", *sorted((src / "page").rglob("*.js"))]:
            z.writestr(js.relative_to(src).as_posix(), source(js))
        for file, (w, h, rgba) in images.items():
            z.writestr("assets/" + file, tga(w, h, rgba, rle=file != meta["app"]["icon"]))
        if meta["app"]["icon"] not in images:
            z.writestr("assets/" + meta["app"]["icon"], icon())
    print(out, out.stat().st_size, "bytes")
    return out


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "counter")
