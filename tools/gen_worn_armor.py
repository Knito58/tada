"""Draws the worn-armor (equipment layer) textures for the Tadarite armor.

Base layer = near-white grey (gets dye-tinted), overlay layer = fixed gold / amethyst details.
Only pixels already used by the vanilla leather UV layout are painted (mask taken from the
existing textures), so ids and dyeing keep working. Run from the repo root:
    python3 tools/gen_worn_armor.py
"""
import random
from PIL import Image

T = 'src/main/resources/assets/tada/textures/entity/equipment/'
G1, G2, G3 = (255, 214, 64, 255), (222, 170, 30, 255), (255, 240, 150, 255)   # gold light/mid/pale
HI, LO = (118, 108, 140, 255), (26, 22, 34, 255)                            # patch highlight / shadow
A1, A2, A3 = (190, 150, 245, 255), (155, 110, 215, 255), (115, 75, 170, 255)  # amethyst


class Canvas:
    def __init__(self, mask, seed):
        self.mask = mask
        self.size = mask.size
        self.m = {(x, y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y))[3] > 0}
        self.base = Image.new('RGBA', mask.size, (0, 0, 0, 0))
        self.ov = Image.new('RGBA', mask.size, (0, 0, 0, 0))
        rnd = random.Random(seed)
        for (x, y) in self.m:  # calm base, tiny noise only (no more "dots")
            v = 196 + rnd.randint(-3, 3)
            self.base.putpixel((x, y), (v, v, v, 255))

    def b(self, x, y, v):
        if (x, y) in self.m:
            self.base.putpixel((x, y), (v, v, v, 255))

    def o(self, x, y, c):
        if (x, y) in self.m:
            self.ov.putpixel((x, y), c)

    def brect(self, x, y, w, h, v):
        for j in range(h):
            for i in range(w):
                self.b(x + i, y + j, v)

    def orect(self, x, y, w, h, c):
        for j in range(h):
            for i in range(w):
                self.o(x + i, y + j, c)

    def patch(self, x, y, w, h, rivets=True):
        """Raised plate: light fill, dark outline on lower/right edge, gold rivets in the corners."""
        self.brect(x, y, w, h, 255)
        for i in range(w):                      # fixed (undyed) edge colours keep plates readable on any dye
            self.b(x + i, y + h - 1, 150)
            self.o(x + i, y, HI)
            self.o(x + i, y + h - 1, LO)
        for j in range(h):
            self.b(x + w - 1, y + j, 165)
            self.o(x + w - 1, y + j, LO)
        if rivets and w >= 3 and h >= 3:
            self.o(x, y, G1)
            self.o(x + w - 1, y, G2)

    def hline(self, x, y, w, dark=None, gold=None):
        for i in range(w):
            if dark is not None:
                self.b(x + i, y, dark)
            if gold:
                self.o(x + i, y, gold[(i + y) % len(gold)])

    def vline(self, x, y, h, dark=None, gold=None):
        for j in range(h):
            if dark is not None:
                self.b(x, y + j, dark)
            if gold:
                self.o(x, y + j, gold[(j + x) % len(gold)])

    def gem(self, x, y):  # 2x2 amethyst in a gold frame
        for dx in (-1, 0, 1, 2):
            self.o(x + dx, y - 1, G2)
            self.o(x + dx, y + 2, G2)
        for dy in (0, 1):
            self.o(x - 1, y + dy, G2)
            self.o(x + 2, y + dy, G2)
        self.o(x, y, A1)
        self.o(x + 1, y, A2)
        self.o(x, y + 1, A2)
        self.o(x + 1, y + 1, A3)

    def save(self, name):
        self.base.save(name + '.png')
        self.ov.save(name + '_overlay.png')


def shade_faces(c, faces):
    """Subtle edge shading per face so the surface reads as plates, not noise."""
    for (x, y, w, h) in faces:
        for i in range(w):
            c.b(x + i, y + h - 1, 200)
        for j in range(h):
            c.b(x + w - 1, y + j, 208)


def humanoid(src, dst):
    c = Canvas(Image.open(src + '.png').convert('RGBA'), 1)
    # --- helmet: faces right(0,8) front(8,8) left(16,8) back(24,8), top(8,0)
    shade_faces(c, [(0, 8, 8, 8), (8, 8, 8, 8), (16, 8, 8, 8), (24, 8, 8, 8)])
    c.hline(0, 8, 32, gold=[G2])  # solid gold rim
    c.hline(0, 9, 32, dark=196)
    c.hline(0, 10, 32, dark=190)
    
    for (x, y, col) in ((11, 9, A1), (12, 9, A2)):  # brow gem (2 px wide, sits under the rim)
        c.o(x, y, col)
    c.o(11, 10, A2); c.o(12, 10, A3)
    c.brect(8, 0, 8, 8, 232); c.brect(8, 0, 8, 1, 250)
    c.vline(11, 0, 8, dark=185); c.vline(12, 0, 8, dark=185)  # crest seam on top
    c.vline(11, 1, 7, gold=[G1, G2]) if False else None
    for y in range(1, 8, 2):
        c.o(11, y, G1); c.o(12, y + 1, G2)
    c.hline(8, 7, 8, dark=180)
    # cheek guards (rows 11-14 where present): darker plate with gold edge
    for x0 in (0, 16, 24):
        pass
    for (x, y) in list(c.m):
        if 11 <= y <= 14 and x < 32:
            c.b(x, y, 214 if (x + y) % 2 else 218)
            if y == 14 or (y + 1 <= 14 and (x, y + 1) not in c.m):
                c.o(x, y, G2)
    # --- chestplate body: right(16,20) front(20,20) left(28,20) back(32,20), rows 20..28
    shade_faces(c, [(16, 20, 4, 9), (20, 20, 8, 9), (28, 20, 4, 9), (32, 20, 8, 9)])
    # collar
    c.hline(20, 20, 8, dark=176); c.hline(20, 21, 8, dark=240)
    c.hline(32, 20, 8, dark=176); c.hline(32, 21, 8, dark=240)
    # pectoral plates
    c.patch(20, 22, 3, 4, rivets=False); c.patch(25, 22, 3, 4, rivets=False)
    c.vline(23, 21, 6, dark=170); c.vline(24, 21, 6, dark=170)
    c.gem(23, 22)
    # belt / waist
    for xs in (16, 20, 28, 32):
        w = 4 if xs in (16, 28) else 8
        c.hline(xs, 27, w, dark=168)
        c.hline(xs, 27, w, gold=[G2]) if xs in (20, 32) else None
        c.hline(xs, 28, w, dark=190)
    # back plate: spine seam + shoulder blades
    c.patch(32, 22, 3, 4, rivets=False); c.patch(37, 22, 3, 4, rivets=False)
    c.vline(35, 21, 6, dark=170); c.vline(36, 21, 6, dark=170)
    # flanks: vertical gold seam
    for xs in (17, 30):
        c.vline(xs, 22, 5, dark=176)
    # --- arms (sleeves rows 20..25): outer 40, front 44, inner 48, back 52 (right arm; left is mirrored)
    shade_faces(c, [(40, 20, 4, 6), (44, 20, 4, 6), (48, 20, 4, 6), (52, 20, 4, 6)])
    for xs in (40, 44, 48, 52):
        c.patch(xs, 20, 4, 2, rivets=False)        # shoulder pad
        c.hline(xs, 22, 4, dark=178)
    # elbow patches on outer / back / inner, with cuff stitching underneath
    for xs in (40, 48, 52):
        c.patch(xs, 23, 4, 3)
    c.hline(44, 25, 4, dark=172); c.o(45, 25, G2); c.o(46, 25, G2)  # front cuff
    c.hline(40, 22, 16, dark=172)
    # top / bottom faces of the arm
    c.brect(44, 16, 4, 4, 240); c.brect(48, 16, 4, 4, 175)
    # --- boots: legs rows 26..31, faces outer(0) front(4) inner(8) back(12)
    shade_faces(c, [(0, 26, 4, 6), (4, 26, 4, 6), (8, 26, 4, 6), (12, 26, 4, 6)])
    c.hline(0, 26, 16, dark=240); c.hline(0, 26, 16, gold=[G2])    # cuff top
    c.hline(0, 27, 16, dark=172)
    c.hline(0, 31, 16, dark=150)                    # sole
    c.hline(0, 30, 16, dark=178)
    c.patch(4, 28, 4, 2, rivets=False)              # toe cap on front
    c.brect(8, 16, 4, 4, 150)                       # sole underside
    for y in range(16, 20):
        for x in range(8, 12):
            if (x + y) % 3 == 0:
                c.b(x, y, 135)
    c.save(dst)


def leggings(src, dst):
    c = Canvas(Image.open(src + '.png').convert('RGBA'), 2)
    # legs: outer(0) front(4) inner(8) back(12), rows 20..28
    shade_faces(c, [(0, 20, 4, 9), (4, 20, 4, 9), (8, 20, 4, 9), (12, 20, 4, 9)])
    for xs in (0, 4, 8, 12):
        c.hline(xs, 20, 4, dark=238)
        c.patch(xs, 25, 4, 3) if xs in (0, 4, 8) else c.hline(xs, 25, 4, dark=190)
        c.hline(xs, 28, 4, dark=170)  # hem
        if xs in (0, 4): c.hline(xs, 28, 4, gold=[G2])
    # thigh stripe on the outer face + thigh plates on the front
    c.vline(1, 21, 4, dark=176)
    c.vline(5, 21, 4, dark=185); c.vline(6, 21, 4, dark=185)
    c.vline(9, 21, 4, dark=190)
    c.brect(4, 16, 4, 4, 235); c.brect(8, 16, 4, 4, 235)
    # waist: right(16) front(20) left(28) back(32), rows 27..31
    shade_faces(c, [(16, 27, 4, 5), (20, 27, 8, 5), (28, 27, 4, 5), (32, 27, 8, 5)])
    for xs, w in ((16, 4), (20, 8), (28, 4), (32, 8)):
        c.hline(xs, 27, w, dark=235)
        c.hline(xs, 27, w, gold=[G2]) if xs in (20, 32) else None
        c.hline(xs, 28, w, dark=170)
        c.hline(xs, 31, w, dark=176)
    # buckle with amethyst, back yoke
    c.brect(23, 28, 2, 3, 252); c.o(23, 28, G1); c.o(24, 28, G2); c.o(23, 29, A1); c.o(24, 29, A2)
    c.vline(35, 28, 3, dark=170); c.vline(36, 28, 3, dark=170)
    c.save(dst)


def baby(src, dst):
    """Baby model uses a 64x64 sheet with another UV layout; give every block the same plate look."""
    c = Canvas(Image.open(src + '.png').convert('RGBA'), 3)
    for (x, y) in list(c.m):
        below = (x, y + 1) in c.m; right = (x + 1, y) in c.m
        above = (x, y - 1) in c.m; left = (x - 1, y) in c.m
        if not below: c.b(x, y, 168)
        elif not right: c.b(x, y, 196)
        elif not above: c.b(x, y, 246); c.o(x, y, G1 if (x // 2) % 2 == 0 else G2)
        if y % 6 == 3 and below and above: c.b(x, y, 190)
    c.save(dst)


for layer, fn, in (('humanoid', humanoid), ('humanoid_leggings', leggings), ('humanoid_baby', baby)):
    p = T + layer + '/obsidian'
    fn(p, p)
