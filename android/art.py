"""Takes the pictures and the tables of names out of the band app, for the phone app.

Usage: art.py <folder>. Needs dist/pet.bin (python build.py pet). Nothing is kept
in two places: names, eyes and elements come from the band's own scripts."""
import re
import struct
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).parent.parent
INC = ROOT / "apps/pet/inc"
WANTED = re.compile(r"(p\d+|e\d+[hbs]|[mn]\d\d|egg\d_\d|h\d|w\d[dn]\d|a_\w+|grave|heart|note|zzz|drop|unk"
                    r"|apel|pisang|semangka|nasi|ikan|roti|burger|pizza|kentang|air|susu|boba|suntik|tablet|sirup"
                    r"|b_(w\d|book|compass|more|hall))\.png")


def png(tga):
    """The band's paletted picture as an ordinary paletted PNG."""
    w, h = struct.unpack_from("<HH", tga, 12)
    at = 18 + tga[0]
    pal, body = tga[at:at + 1024], tga[at + 1024:]
    px = bytearray()
    if tga[2] == 9:
        i = 0
        while len(px) < w * h:
            n = (body[i] & 127) + 1
            if body[i] & 128:
                px += body[i + 1:i + 2] * n
                i += 2
            else:
                px += body[i + 1:i + 1 + n]
                i += 1 + n
    else:
        px += body[:w * h]
    assert len(px) == w * h
    used = max(px) + 1
    part = lambda kind, d: struct.pack(">I", len(d)) + kind + d + struct.pack(">I", zlib.crc32(kind + d))
    rows = b"".join(b"\0" + px[y * w:(y + 1) * w] for y in range(h))
    return (b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0))
            + part(b"PLTE", b"".join(bytes((pal[i * 4 + 2], pal[i * 4 + 1], pal[i * 4])) for i in range(used)))
            + part(b"tRNS", bytes(pal[i * 4 + 3] for i in range(used))) + part(b"IDAT", zlib.compress(rows, 9)) + part(b"IEND", b""))


def tables():
    core, wild, eyes = ((INC / n).read_text() for n in ("core.js", "wild.js", "eyes.js"))
    words = lambda js, name: "".join(re.findall(r"'([^']*)'", re.search(r"const %s = \((.*?)\)\.split" % name, js, re.S)[1])).split()
    forms, wilds = words(core, "FORMS"), words(wild, "NAMES")
    kinds = re.findall(r"\{ name: '(\w+)', w: \d+, rar: (\d)", core)
    numbers = lambda name: [int(n) for n in re.search(name + r" = \[([-\d, ]+)\]", wild)[1].split(",")]
    pet, form = numbers("PET_ELEM"), numbers("FORM_ELEM")
    element = [5 if i > 71 else form[i % 9] if form[i % 9] >= 0 else pet[i // 9] for i in range(80)]
    beats = re.findall(r"\[([\d, ]*)\]", re.search(r"const BEATS = \[(.*)\];", wild)[1])
    look = re.findall(r"\[(\d+), (\d+), (\d+), (\d+)\]", eyes)
    assert (len(forms), len(wilds), len(kinds), len(look)) == (80, 64, 8, 80) and len(beats) == 8
    return "\n".join([" ".join(forms), " ".join(wilds), " ".join(k[0] for k in kinds), " ".join(k[1] for k in kinds),
                      " ".join(map(str, element)), " ".join(",".join(e) for e in look),
                      " ".join(b.replace(" ", "") or "-" for b in beats)]) + "\n"


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(ROOT / "dist/pet.bin") as z:
        for name in z.namelist():
            file = name.removeprefix("assets/")
            if file != name and WANTED.fullmatch(file):
                (out / file).write_bytes(png(z.read(name)))
                count += 1
    (out / "tables.txt").write_text(tables())
    (out / "pixel.ttf").write_bytes((Path(__file__).parent / "fonts/PixelifySans.ttf").read_bytes())
    print(count, "pictures")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
