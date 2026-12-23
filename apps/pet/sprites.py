"""Pixel art for PixelPet.

Pets are drawn on a 22x18 canvas from a shared body (left half, mirrored) plus
features per species, so every species gets a baby, teen and adult form.
"""
from pathlib import Path
COL = {
    ".": (0, 0, 0, 0), "O": (43, 33, 64, 255), "K": (30, 22, 46, 255), "W": (255, 247, 230, 255),
    "S": (255, 140, 105, 255), "G": (76, 187, 92, 255), "P": (255, 122, 158, 255),
    "Y": (255, 214, 64, 255), "R": (226, 58, 74, 255), "T": (92, 190, 255, 255),
    "C": (104, 120, 146, 255), "D": (120, 74, 40, 255), "M": (255, 255, 255, 255),
    "H": (168, 172, 188, 255), "X": (104, 108, 128, 255), "A": (255, 152, 40, 255),
    "N": (218, 156, 88, 255), "E": (150, 220, 110, 255), "U": (200, 234, 255, 255),
}
W, H, HALF_W = 22, 18, 11
SHAPE = {  # stage: (top row, eye row, rows)
    1: (9, 11, "....OOOO ...OBBBB ..OBBBBB ..OBBBBB ..OBBBBB ..OBBLLL ..OBBLLL ...OBBBB ....OOOO"),
    2: (7, 10, "....OOOO ...OBBBB ..OBBBBB ..OBBBBB ..OBBBBB ..OBBBBB .OOBBLLL OBOBLLLL .OOBBLLL ...OBBOO ...OOO.."),
    3: (5, 9, "....OOOO ..OOBBBB .OBBBBBB .OBBBBBB .OBBBBBB .OBBBBBB .OBBBBBB ..OBBBBB .OBBLLLL OBBOLLLL OOOBLLLL ..OBBBOO ..OOOO.."),
}
#            body             belly            accent
SPECIES = [
    ("tunas", (112, 206, 160), (214, 250, 226), (76, 187, 92)),
    ("ayam", (250, 244, 230), (255, 255, 255), (226, 58, 74)),
    ("kadal", (120, 200, 72), (232, 244, 160), (255, 196, 60)),
    ("kucing", (240, 166, 86), (255, 234, 206), (196, 108, 44)),
    ("pinguin", (66, 84, 140), (255, 255, 255), (255, 152, 40)),
    ("axolotl", (255, 176, 200), (255, 226, 234), (226, 76, 140)),
    ("rubah", (240, 112, 48), (255, 244, 232), (150, 58, 30)),
    ("naga", (206, 48, 66), (255, 214, 110), (128, 28, 92)),
]
RARITY = [0, 0, 0, 1, 1, 2, 2, 3]
EGGS = [((255, 247, 230), (190, 170, 150)), ((214, 246, 220), (76, 187, 92)),
        ((206, 226, 255), (92, 120, 230)), ((255, 226, 120), (226, 58, 74))]
MOODS = ("idle", "blink", "happy", "eat", "sad", "sick", "walk1", "walk2", "sp1", "sp2")


def rgb(c):
    return (*c, 255)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a[:3], b[:3])) + (255,)


class Pet:
    def __init__(self, sp, stage, mood):
        self.name, b, l, v = SPECIES[sp]
        if self.name == "ayam" and stage == 1:
            b, l = (255, 220, 84), (255, 242, 180)
        b, l, v = rgb(b), rgb(l), rgb(v)
        if mood == "sick":
            b, l, v = (mix(c, (150, 180, 90), .6) for c in (b, l, v))
        self.c = dict(COL, B=b, L=l, V=v)
        self.stage, self.mood = stage, mood
        self.g = [[COL["."]] * W for _ in range(H)]
        self.top, self.eye, rows = SHAPE[stage]
        self.edge = {1: 5, 2: 5, 3: 4}[stage]          # leftmost head column
        self.back()
        self.half(self.top, 3, rows)
        self.shade()
        self.front()
        self.face()

    def put(self, y, x, c):
        if 0 <= y < H and 0 <= x < W:
            self.g[y][x] = self.c[c] if isinstance(c, str) else c

    def pair(self, y, xs, c):
        for x in xs:
            self.put(y, x, c)
            self.put(y, W - 1 - x, c)

    def half(self, y, x, rows):
        """Draw rows on the left half and mirror them."""
        for j, row in enumerate(rows.split()):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.pair(y + j, [x + i], ch)

    def full(self, y, x, rows):
        for j, row in enumerate(rows.split()):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.put(y + j, x + i, ch)

    def shade(self):
        b, o = self.c["B"], self.c["O"]
        light, dark = mix(b, (255, 255, 255), .3), mix(b, (40, 20, 70), .2)
        src = [r[:] for r in self.g]
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if src[y][x] == b:
                    if src[y + 1][x] == o or src[y][x + 1] == o:
                        self.g[y][x] = dark
                    elif src[y - 1][x] == o and x < W // 2 + 2:
                        self.g[y][x] = light

    def back(self):
        n, st, t = self.name, self.stage, self.top
        if n == "naga":
            if st == 1:
                self.half(11, 2, "O.. VO. OVO .OO")
            elif st == 2:
                self.half(8, 0, "O.... OO... OVO.. OVVO. OVVVO .OVVO ..OO.")
            else:
                self.half(3, 0, "O.... OO... OVO.. OVVO. OVVVO OVVVV OVOVV OO.OV O...O")
            self.full(12 if st > 1 else 13, 17, "...Y. ..YYY ..OBO .OBO. OBO.." if st > 1 else "..Y.. .YYY. OBO..")
        elif n == "kadal":
            self.full(12, 16, "....O. ...OBO ...OBO .OOBO. OBBO.. .OO..." if st > 1 else "...... ....O. ...OBO .OOBO. ..OO..")
        elif n == "kucing":
            self.full(9 if st == 3 else 11, 17 if st > 1 else 16, "..OO. ..OVO ...OBO ..OBO OOBO. .OO.." if st > 1 else "..... ..OO. ..OVO .OBO. .OO..")
        elif n == "rubah":
            self.full(8 if st == 3 else 10, 16, "...OO. ..OLLO .OLLLO .OBBBO OBBBBO OBBBO. .OOO.." if st > 1 else "...... ..OO.. .OLLO. .OBBO. .OBO..")
        elif n == "axolotl":
            e = self.edge
            self.half(self.eye - 2, e - 4, "V..V .V.V ..VV VVVV ..VV .V.V" if st > 1 else "...V V..V .VVV ..VV .V..")

    def front(self):
        n, st, t, e = self.name, self.stage, self.top, self.eye
        if n == "tunas":
            if st == 1:
                self.half(t - 3, 3, ".....G.. ......GG .......G")
            elif st == 2:
                self.half(t - 3, 3, "....GG.. .....GG. ......GG")
            else:
                self.half(t - 4, 3, ".......P ......PP ...GGPYY ....GGPP")
        elif n == "ayam":
            if st > 1:
                self.half(t - 2, 3, ".....R.R ......RR .....RRR")
            else:
                self.half(t - 1, 3, ".......Y")
            self.pair(H - 1, [6, 7] if st == 3 else [7, 8], "A")
        elif n == "kadal":
            for x in ([10, 8] if st == 1 else [10, 8, 6]):
                self.pair(t - 1, [x], "V")
            self.pair(t + 1, [9] if st < 3 else [7, 10], mix(self.c["B"], (20, 90, 40), .45))
            if st == 3:
                self.pair(t - 2, [10], "V")
        elif n == "kucing":
            self.half(t - 2, 3, "..O..... ..OO.... ..OPOOOO ..OBBBBB")
            self.pair(t + 1, [10], "V")
            if st > 1:
                self.pair(t + 2, [10], "V")
                self.pair(t + 1, [8], "V")
        elif n == "pinguin":
            for y in range(e - 1, e + 4):
                self.pair(y, range(7 if y in (e - 1, e + 3) else 6, 11), "L")
            self.pair(H - 1, [6, 7, 8] if st > 1 else [8, 9], "A")
        elif n == "rubah":
            self.half(t - 3, 3, "..O..... ..OO.... ..OVO... ..OVBOOO ..OBBBBB")
            for y in range(e + 1, e + 4):
                self.pair(y, range(6, 9 + (y - e)), "L")
            if st > 1:
                self.pair(H - 2, [7, 8], "V")
        elif n == "axolotl":
            self.pair(t + 1, [8], "P")
        elif n == "naga":
            if st == 1:
                self.half(t - 2, 3, "...Y.... ...YO...")
            else:
                self.half(t - 4, 3, ".Y...... .YY..... ..YY.... ..OYO...")
            self.pair(t - 1, [10], "Y")
            if st == 3:
                self.pair(t - 2, [10], "Y")
                self.pair(t + 1, [10], "Y")
                self.pair(t + 2, [10], "Y")

    def face(self):
        m, r = self.mood, self.eye
        beak = self.name in ("ayam", "pinguin")
        if m in ("blink", "sp1") and not (m == "sp1" and self.name in ("naga", "kadal", "axolotl")):
            self.pair(r + 1, [7, 8], "K")
        elif m in ("happy", "sp2") and self.name != "naga" or m == "happy":
            self.pair(r, [8], "K"); self.pair(r + 1, [7, 9], "K")
        elif m == "sick":
            self.pair(r - 1, [7, 9], "K"); self.pair(r, [8], "K"); self.pair(r + 1, [7, 9], "K")
        else:
            self.pair(r, [8], "K"); self.pair(r + 1, [8], "K")
            if self.name == "naga" and self.stage > 1:
                self.pair(r - 1, [7], "K")                 # fierce brow
        if m == "sad":
            self.pair(r + 2, [8], "T")
        elif m != "sick":
            self.pair(r + 2, [7], "P")
        if beak:
            self.pair(r + 2, [9, 10], "A")
            self.pair(r + 3, [10], "R" if m in ("happy", "eat") else "A")
            if self.name == "ayam" and self.stage > 1 and m not in ("happy", "eat"):
                self.pair(r + 4, [10], "R")
        elif m in ("sad", "sick"):
            self.pair(r + 3, [10], "K"); self.pair(r + 4, [9], "K")
        elif self.name == "axolotl":
            self.pair(r + 2, [9], "K"); self.pair(r + 3, [10], "R" if m in ("happy", "eat") else "K")
        else:
            self.pair(r + 2, [10], "K")
            if m in ("happy", "eat"):
                self.pair(r + 3, [10], "R")


def squash(g, n):
    """Crouch: drop n rows from the belly and move the head down."""
    return [[COL["."]] * W for _ in range(n)] + g[:H - 3 - n] + g[H - 3:]


def ring(p, y, x):
    for dy, dx in ((0, 1), (1, 0), (1, 2), (2, 1)):
        p.put(y + dy, x + dx, "T")
    p.put(y + 1, x + 1, "U")


def pet(sp, stage, mood):
    p = Pet(sp, stage, mood)
    g, n, r = p.g, p.name, p.eye
    if mood in ("walk1", "walk2"):
        if stage == 1:
            return squash(g, 1) if mood == "walk2" else g
        for x in (range(11) if mood == "walk1" else range(11, 22)):   # lift one foot
            if g[17][x][3]:
                g[16][x] = COL["O"]
            g[17][x] = COL["."]
    if not mood.startswith("sp"):
        return g
    two = mood == "sp2"
    if n == "tunas":
        t = p.top
        p.half(max(0, t - 4), 3, "......PP .....PPY ......PP" if two else "........ .......P ......PP")
        for y, x in ((3, 2), (8, 0), (6, 20), (11, 21)) if two else ((5, 1), (10, 1), (4, 20), (9, 21)):
            p.put(y, x, "P")
    elif n == "ayam":
        if two:
            g = p.g = squash(g, 3)
        for x in (1, 3, 19, 20):
            p.put(17, x, "Y")
    elif n == "kadal":
        y = r + 3
        p.pair(y, [10], "R")
        if two:
            for x in range(11, 20):
                p.put(y, x, "R")
            p.put(y - 1, 20, "K"); p.put(y, 20, "K"); p.put(y - 1, 19, "U"); p.put(y - 1, 21, "U")
        else:
            p.put(y - 4, 20, "K"); p.put(y - 5, 19, "U"); p.put(y - 5, 21, "U")
    elif n == "kucing":
        p.full(14, 0 if two else 18, ".PP. PMPP PPMP .PP.")
    elif n == "pinguin":
        g = [[COL["."]] * W for _ in range(H)]
        for y in range(H):
            for x in range(18):
                g[y][x + 2] = p.g[17 - x][y + 2]                      # lie down
        low = max(y for y in range(H) if any(c[3] for c in g[y]))
        g = [[COL["."]] * W for _ in range(17 - low)] + g[:low + 1]
        for x in ((0, 1, 21) if two else (0, 20)):
            g[17][x] = COL["M"]
    elif n == "axolotl":
        for y, x in ((1, 1), (4, 18), (0, 10)) if two else ((5, 0), (8, 19)):
            ring(p, y, x)
    elif n == "rubah":
        if not two:
            g = squash(g, 3 if stage > 1 else 1)
    elif n == "naga":
        flame = "RA RAY RAAY RAAYY RRAAYY RRAAYYM" if two else "RA RAY"
        for j, row in enumerate(flame.split()):
            for i, ch in enumerate(row):
                p.pair(r + 3 + j, [11 - len(row) + i], ch)
        p.pair(r + 2, [10], "K")
    return g


EGG = ("........ ........ ......OO ....OOWW ...OWWWW ...OWWWW ..OWWSSW ..OWWSSW "
       ".OWWWWWW .OWSWWWW .OWSSWWW .OWWWWWS .OWWWWSS ..OWWWWW ...OOWWW .....OOO")
GRAVE = ("........ ........ ........ .....OOO ....OHHH ...OHHHH ...OHHHH ...OHXXX "
         "...OHHHH ...OHXXX ...OHHHH ...OHHXX ...OHHHH .G.OHHHH .GGOHHHH GGGGOOOO")


def still(art, extra=()):
    c = dict(COL, **dict(extra))
    g = [[COL["."]] * W for _ in range(2)]
    return g + [[COL["."]] * 3 + [c[ch] for ch in row + row[::-1]] + [COL["."]] * 3 for row in art.split()]


def egg(rarity, cracked=False):
    shell, spot = EGGS[rarity]
    g = still(EGG, {"W": rgb(shell), "S": rgb(spot)})
    if cracked:
        for x, y in zip(range(5, 17), (8, 7, 8, 9, 8, 7, 8, 9, 8, 7, 8, 9)):
            g[y + 2][x] = COL["K"]
    return g


def hatch(sp):
    shell, g = egg(RARITY[sp]), pet(sp, 1, "happy")
    if SPECIES[sp][0] in ("kadal", "kucing", "rubah"):      # tail is still inside the shell
        g = [row[:17] + [COL["."]] * 5 for row in g]
    g = g[3:] + [[COL["."]] * W for _ in range(3)]
    for y in range(11, H):
        for x in range(W):
            if y >= (12 if x % 4 < 2 else 11):
                g[y][x] = shell[y][x]
    return g


def scale(g, n):
    w, h = len(g[0]) * n, len(g) * n
    return w, h, [g[y // n][x // n] for y in range(h) for x in range(w)]


FRAMES = {1: 2, 2: 2, 3: 2, 4: 3, 5: 4, 6: 3, 7: 2}      # animation length per weather
CLOUD = ".....MMMM....... ...MMMMMMMM.MM.. ..MMMMMMMMMMMMM. MMMMMMMMMMMMMMMM HHHHHHHHHHHHHHHH"


def scene(night, kind, frame):
    """192x192 backdrop: 1 sunny, 2 hot, 3 cloudy, 4 rain, 5 storm, 6 snow, 7 fog."""
    sky, far = ((24, 26, 66), (38, 42, 92)) if night else ((122, 206, 255), (170, 226, 255))
    hill, grass, tuft = ((26, 62, 62), (30, 84, 60), (44, 110, 74)) if night \
        else ((120, 206, 130), (92, 190, 92), (66, 158, 76))
    if kind == 2:
        sky, far = ((52, 26, 66), (92, 42, 72)) if night else ((255, 186, 92), (255, 222, 130))
        hill, grass, tuft = (mix(c, (220, 170, 60), .35) for c in (hill, grass, tuft))
    if kind in (4, 5):
        dim = .45 if kind == 4 else .7
        sky, far, hill, grass, tuft = (mix(c, (40, 46, 78), dim * (.6 if i > 1 else 1)) for i, c in enumerate((sky, far, hill, grass, tuft)))
    if kind == 3:
        sky, far = mix(sky, (120, 130, 150), .4), mix(far, (150, 160, 180), .4)
    if kind == 6:
        sky, far = mix(sky, (150, 170, 200), .4), mix(far, (190, 205, 225), .4)
        hill, grass, tuft = (mix(c, (235, 244, 255), .55 if night else .85) for c in (hill, grass, tuft))
    if kind == 5 and frame == 3:
        sky, far = (176, 180, 220), (206, 210, 240)
    n = 48                                                  # cells of 4 px
    g = [[rgb((sky if y < 22 else far)[:3]) for _ in range(n)] for y in range(n)]

    def dot(x, y, c, w=1, h=1):
        for j in range(y, y + h):
            for i in range(x, x + w):
                if 0 <= i < n and 0 <= j < n:
                    g[j][i] = rgb(c[:3])

    def cloud(x, y, light, dark):
        for j, row in enumerate(CLOUD.split()):
            for i, ch in enumerate(row):
                if ch != ".":
                    dot(x + i, y + j, light if ch == "M" else dark)

    if night and kind in (1, 2, 3):
        for i, (x, y) in enumerate(((4, 5), (12, 14), (20, 4), (28, 10), (44, 18), (24, 20), (8, 22))):
            dot(x, y, COL["W"] if (i + frame) % 3 else COL["C"], 1, 1)
    if kind in (1, 2, 3):
        r, c = (6 if kind == 2 else 4), COL["W"] if night else (255, 120, 40) if kind == 2 else COL["Y"]
        for y in range(n // 2):
            for x in range(n):
                d = (x - 38) ** 2 + (y - 9) ** 2
                if d <= r * r:
                    g[y][x] = rgb((mix(c, (255, 240, 120), .7) if kind == 2 and d < 12 and not night else c)[:3])
        if not night and kind != 3:
            o = r + 2 + frame
            for dx, dy in ((o, 0), (-o, 0), (0, o), (0, -o), (o - 2, o - 2), (2 - o, o - 2), (o - 2, 2 - o), (2 - o, 2 - o)):
                dot(38 + dx, 9 + dy, c, 1, 1)
    for x in range(24):
        top = 15 - (3 if 3 <= x <= 9 else 2 if 1 <= x <= 11 or 17 <= x <= 22 else 0)
        dot(x * 2, top * 2, hill, 2, n)
        for y in range(18, 24):
            dot(x * 2, y * 2, tuft if (x * 7 + y * 5) % 11 == 0 else grass, 2, 2)
    white, grey = ((150, 156, 190), (110, 116, 150)) if night else ((255, 255, 255), (214, 226, 240))
    if kind == 1:
        cloud(4 + frame, 8, white, grey)
    if kind == 3:
        cloud(1 + frame, 4, white, grey); cloud(26 - frame, 9, white, grey); cloud(9 + frame, 15, grey, mix(grey, (90, 96, 120), .3))
    if kind in (4, 5, 6):
        light, dark = ((150, 158, 180), (112, 120, 146)) if kind != 5 else ((88, 92, 118), (62, 66, 92))
        for x, y in ((-4, 1), (10, 0), (24, 2), (36, 0)):
            cloud(x, y, light, dark)
    if kind in (4, 5):
        many = 26 if kind == 4 else 40
        for i in range(many):
            y = (i * 19 + frame * 13) % 40 + 6
            dot((i * 11 + 3 - frame) % n, y, (150, 205, 255), 1, 3)
        for i in range(5):                                  # splashes
            dot((i * 11 + frame * 5) % n, 40 + i % 3 * 3, (190, 225, 255), 2, 1)
    if kind == 5 and frame == 3:
        for x, y in ((30, 7), (29, 9), (28, 11), (30, 12), (32, 12), (31, 14), (30, 16), (29, 18), (28, 20)):
            dot(x, y, COL["Y"], 2, 2)
    if kind == 6:
        for i in range(24):
            dot((i * 13 + (frame + i) % 2) % n, (i * 17 + frame * 14) % 42 + 5, (255, 255, 255), 1 + i % 2, 1 + i % 2)
    if kind == 7:
        haze = (90, 94, 120) if night else (226, 230, 236)
        g = [[rgb(mix(c, haze, .5 + (.28 if y % 8 < 4 and (x + frame * 5 + y // 8 * 13) % 48 < 34 else 0))[:3]) for x, c in enumerate(row)] for y, row in enumerate(g)]
    return scale(g, 4)


ARROWS = {  # path on a 32x32 grid, the head points along the last leg
    "S": [(16, 30), (16, 10)], "L": [(22, 30), (22, 14), (12, 14)], "SL": [(20, 30), (20, 20), (12, 12)],
    "HL": [(23, 30), (23, 7), (13, 17)], "UL": [(23, 30), (23, 8), (10, 8), (10, 18)],
}


def arrow(path, color=(123, 224, 138, 255)):
    n, legs = 32, list(zip(path, path[1:]))
    (ax, ay), (bx, by) = legs[-1]
    size = ((bx - ax) ** 2 + (by - ay) ** 2) ** .5
    dx, dy = (bx - ax) / size, (by - ay) / size

    def inside(x, y):
        along, across = (x - bx) * dx + (y - by) * dy, abs((x - bx) * -dy + (y - by) * dx)
        if 0 <= along <= 8 and across <= (8 - along) * 1.05:
            return True
        for (px, py), (qx, qy) in legs:
            d = (qx - px) ** 2 + (qy - py) ** 2
            t = max(0, min(1, ((x - px) * (qx - px) + (y - py) * (qy - py)) / d))
            if (x - px - t * (qx - px)) ** 2 + (y - py - t * (qy - py)) ** 2 <= 2.6 ** 2:
                return True
        return False
    return [[color if inside(x, y) else COL["."] for x in range(n)] for y in range(n)]


def sign(rows, n=2):
    return scale([[COL[c] for c in r] for r in rows.split()], 32 // 16 * n * 2)


def images():
    out = {}
    for a, path in ARROWS.items():
        out[f"a_{a}.png"] = scale(arrow(path), 4)
        if a != "S":
            out[f"a_{a[:-1]}R.png"] = scale([row[::-1] for row in arrow(path)], 4)
    out["a_O.png"] = scale([[(123, 224, 138, 255) if 9 <= ((x - 15.5) ** 2 + (y - 15.5) ** 2) ** .5 <= 13.5 else COL["."] for x in range(32)] for y in range(32)], 4)
    out["a_D.png"] = sign("................ ................ ....DD.......... ....DDRRRRRRR... ....DDRRRRRRRR.. ....DDRRMMMRRRR. ....DDRRMMMRRRR. ....DDRRRRRRRR.. ....DDRRRRRRR... ....DD.......... ....DD.......... ....DD.......... ....DD.......... ....DD.......... ..GGGGGG........ ................")
    out["a_X.png"] = sign("................ .....YYYYYY..... ....YYYYYYYY.... ...YYY....YYY... ...YYY....YYY... ..........YYY... .........YYY.... ........YYY..... .......YYY...... .......YYY...... .......YYY...... ................ .......YYY...... .......YYY...... .......YYY...... ................")
    out["a_wait.png"] = sign("................ .....XXXXXX..... ....XHHHHHHX.... ....XTTTTTTX.... ....XTTTTTTX.... ....XTTWWTTX.... ....XTWWWWTX.... ....XTWWWWTX.... ....XTTWWTTX.... ....XTTWWTTX.... ....XTTTTTTX.... ....XTTTTTTX.... ....XHHMMHHX.... .....XXXXXX..... ................ ................")
    import sys
    sys.path.insert(0, str(Path(__file__).parents[2] / "desain"))
    import ekspor, ikon
    out.update(ikon.pictures())                                    # buttons, food, small signs
    new, eyes, tops = ekspor.images(FRAMES)                        # pets, monsters, backdrops
    assert not set(new) & set(out), set(new) & set(out)
    out.update(new)
    rows = ",\n  ".join(", ".join(map(str, eyes[i:i + 9])) for i in range(0, 80, 9))
    (Path(__file__).parent / "inc/eyes.js").write_text(
        "// Written by sprites.py: where the eye pictures go, x y w h on the 128 px pet.\nconst EYES = [\n  " + rows + "];\n"
        "// Where an ornament sits on each wild monster, x y on its 64 px picture.\nconst TOPS = [\n  " +
        ",\n  ".join(", ".join(str(list(p)) for p in row) for row in tops) + "];\n")
    return out
