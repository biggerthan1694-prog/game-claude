#!/usr/bin/env python3
"""Draws the static artwork and resources for every screen size, plus preview.png.

Design space is 320x360. The mapping to a real screen (scale s, offset ox/oy)
must stay identical to WatchView.mc.
"""
import math, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
SIZES = [("rectangle", 320, 360), ("round", 260, 260), ("round", 360, 360),
         ("round", 390, 390), ("round", 416, 416), ("round", 454, 454)]
SS = 4  # supersampling

GREEN, BROWN, PINK = "#9CC653", "#57302A", "#B4238C"
LCD, INK, CREAM, WHITE = "#B4BC8C", "#111111", "#FFE27A", "#FFFFFF"


def mapping(shape, w, h):
    s = w / 450.0 if shape == "round" else min(w / 320.0, h / 360.0)
    return s, w / 2 - 160 * s, h / 2 - 180 * s


class Pen:
    def __init__(self, d, s, ox, oy):
        self.d, self.s, self.ox, self.oy = d, s, ox, oy

    def p(self, x, y):
        return ((self.ox + x * self.s) * SS, (self.oy + y * self.s) * SS)

    def w(self, v):
        return max(1, round(v * self.s * SS))

    def ellipse(self, cx, cy, rx, ry, fill, line=INK, lw=2.5):
        self.d.ellipse([self.p(cx - rx, cy - ry), self.p(cx + rx, cy + ry)],
                       fill=fill, outline=line, width=self.w(lw) if line else 0)

    def poly(self, pts, fill, line=INK, lw=2.5):
        q = [self.p(*v) for v in pts]
        self.d.polygon(q, fill=fill)
        if line:
            self.d.line(q + q[:2], fill=line, width=self.w(lw), joint="curve")

    def line(self, pts, fill=INK, lw=2.5):
        self.d.line([self.p(*v) for v in pts], fill=fill, width=self.w(lw), joint="curve")

    def box(self, x0, y0, x1, y1, r, fill, line=None, lw=0):
        self.d.rounded_rectangle([self.p(x0, y0), self.p(x1, y1)], radius=self.w(r),
                                 fill=fill, outline=line, width=self.w(lw) if line else 0)

    def text(self, cx, cy, s, size, fill, width=None, stroke=None):
        f = ImageFont.truetype(FONT, self.w(size))
        sw = self.w(1.6) if stroke else 0
        l, t, r, b = f.getbbox(s, stroke_width=sw)
        im = Image.new("RGBA", (r - l, b - t))
        ImageDraw.Draw(im).text((-l, -t), s, font=f, fill=fill,
                                stroke_width=sw, stroke_fill=stroke)
        if width:
            im = im.resize((self.w(width), im.height), Image.LANCZOS)
        x, y = self.p(cx, cy)
        self.d._image.paste(im, (round(x - im.width / 2), round(y - im.height / 2)), im)

    def star(self, cx, cy, r, rot=0):
        pts = []
        for i in range(10):
            a = math.radians(rot - 90 + i * 36)
            k = r if i % 2 == 0 else r * 0.5
            pts.append((cx + k * math.cos(a), cy + k * math.sin(a)))
        self.poly(pts, CREAM, BROWN, 1.8)


def puppy(p):
    """Original mascot: a puppy holding a cookie."""
    tan, light = "#E9A04B", "#FFF1D6"
    p.ellipse(258, 100, 25, 21, "#D93B30")                       # shirt
    for side in (-1, 1):                                          # ears
        p.poly([(258 + side * 32, 56), (258 + side * 34, 20), (258 + side * 10, 36)], tan)
    p.ellipse(258, 62, 36, 31, tan)
    p.ellipse(258, 74, 24, 17, light, None)
    for side in (-1, 1):
        p.ellipse(258 + side * 14, 56, 4.5, 6, INK, None)
        p.ellipse(259 + side * 14, 54, 1.6, 2, WHITE, None)
        p.ellipse(258 + side * 24, 70, 5, 3.5, "#F5827A", None)
    p.ellipse(258, 68, 5.5, 4, INK, None)
    p.ellipse(258, 80, 7, 6, "#8E2F33", INK, 1.8)                 # open mouth
    p.ellipse(284, 100, 15, 15, "#D9A35B", BROWN)                 # cookie
    for dx, dy in ((-6, -4), (4, -7), (6, 4), (-3, 7), (0, 0)):
        p.ellipse(284 + dx, 100 + dy, 2.2, 2.2, BROWN, None)
    p.ellipse(273, 107, 7, 6, light)
    p.ellipse(237, 100, 7, 6, light)


def whale(p):
    """Original mascot: a grumpy whale."""
    blue, belly = "#3F7FD0", "#DCEBFF"
    p.poly([(258, 310), (282, 292), (279, 275), (290, 284), (303, 277), (298, 299), (272, 332)], blue)
    p.ellipse(220, 312, 52, 36, blue)
    p.ellipse(214, 329, 38, 16, belly, None)
    for side in (-1, 1):
        p.ellipse(216 + side * 17, 296, 11, 10, WHITE)
        p.ellipse(216 + side * 14, 298, 4, 5, INK, None)
        p.line([(216 + side * 29, 281), (216 + side * 6, 290)], INK, 4)
    p.line([(200, 323), (208, 317), (224, 317), (232, 323)], INK, 3)
    for x in (-12, 0, 12):
        p.line([(220 + x, 276), (220 + x * 1.7, 263)], WHITE, 3.5)


def background(shape, w, h):
    s, ox, oy = mapping(shape, w, h)
    img = Image.new("RGB", (w * SS, h * SS), GREEN)
    d = ImageDraw.Draw(img)
    d._image = img
    p = Pen(d, s, ox, oy)

    p.text(116, 39, "MONGLE", 38, BROWN, width=176)
    p.line([(28, 62), (204, 62)], BROWN, 4)
    p.text(116, 76, "GLOW LIGHT", 17, PINK, width=150, stroke=WHITE)
    p.text(120, 103, "COOKIE!", 27, BROWN, width=124, stroke=WHITE)
    puppy(p)
    for x, y, r, a in ((36, 92, 12, -12), (20, 115, 9, 10), (196, 94, 9, 15), (218, 31, 7, 0)):
        p.star(x, y, r, a)

    p.box(16, 122, 304, 252, 16, BROWN)
    p.box(23, 129, 297, 245, 10, LCD)

    p.text(92, 265, "ALARM CHRONO", 13, PINK, width=120, stroke=WHITE)
    p.box(44, 277, 140, 318, 7, None, BROWN, 4)
    p.text(92, 298, "WR", 31, BROWN, width=62, stroke=WHITE)
    p.text(92, 329, "WATER", 14, BROWN, stroke=WHITE)
    p.text(92, 344, "RESISTANT", 14, BROWN, stroke=WHITE)
    whale(p)
    for x, y, r, a in ((164, 272, 11, -10), (160, 318, 10, 12), (178, 348, 8, 0),
                       (282, 262, 10, 8), (296, 322, 9, -8), (274, 347, 9, 15)):
        p.star(x, y, r, a)
    return img.resize((w, h), Image.LANCZOS)


# ---- Preview only: mirrors the drawing code in WatchView.mc ----
SEGMENTS = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]


def digit(p, n, x, y, w, h):
    t, m = h * 0.13, h / 2
    def hbar(cy):
        p.poly([(x + 1, cy), (x + 1 + t / 2, cy - t / 2), (x + w - 1 - t / 2, cy - t / 2),
                (x + w - 1, cy), (x + w - 1 - t / 2, cy + t / 2), (x + 1 + t / 2, cy + t / 2)], INK, None)
    def vbar(cx, y0, y1):
        p.poly([(cx, y0 + 1), (cx + t / 2, y0 + 1 + t / 2), (cx + t / 2, y1 - 1 - t / 2),
                (cx, y1 - 1), (cx - t / 2, y1 - 1 - t / 2), (cx - t / 2, y0 + 1 + t / 2)], INK, None)
    b, L, R = SEGMENTS[n], x + t / 2, x + w - t / 2
    if b & 1: hbar(y + t / 2)
    if b & 2: vbar(R, y + t / 4, y + m)
    if b & 4: vbar(R, y + m, y + h - t / 4)
    if b & 8: hbar(y + h - t / 2)
    if b & 16: vbar(L, y + m, y + h - t / 4)
    if b & 32: vbar(L, y + t / 4, y + m)
    if b & 64: hbar(y + m)


def preview(path):
    w, h = 320, 360
    img = background("rectangle", w, h).resize((w * SS, h * SS), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    d._image = img
    p = Pen(d, 1.0, 0, 0)
    # MON 12-26, PM 3:50 37, 84%
    for x, strokes in ((34, [[(0, 4), (0, 0), (1, 2), (2, 0), (2, 4)]]),
                       (60, [[(0, 0), (2, 0), (2, 4), (0, 4), (0, 0)]]),
                       (86, [[(0, 4), (0, 0), (2, 4), (2, 0)]])):
        for s in strokes:
            p.line([(x + a * 10, 139 + b * 8.5) for a, b in s], INK, 3.5)
    x = 118
    for c in "12-26":
        if c == "-":
            p.box(x + 1, 155, x + 13, 160, 0, INK)
            x += 19
        else:
            digit(p, int(c), x, 137, 20, 38)
            x += 25
    digit(p, 3, 125, 191, 29, 48)
    p.box(162, 204, 169, 211, 0, INK)
    p.box(162, 222, 169, 229, 0, INK)
    digit(p, 5, 177, 191, 29, 48)
    digit(p, 0, 212, 191, 29, 48)
    digit(p, 3, 248, 207, 19, 32)
    digit(p, 7, 272, 207, 19, 32)
    for s in ([(0, 4), (0, 0), (2, 0), (2, 2), (0, 2)],):  # P
        p.line([(38 + a * 4.5, 196 + b * 3.5) for a, b in s], INK, 3)
    p.line([(52 + a * 4.5, 196 + b * 3.5) for a, b in [(0, 4), (0, 0), (1, 2), (2, 0), (2, 4)]], INK, 3)
    digit(p, 4, 265, 146, 10, 18)
    digit(p, 8, 252, 146, 10, 18)
    p.line([(279, 163), (290, 147)], INK, 2)
    p.box(278, 147, 282, 151, 0, INK)
    p.box(287, 159, 291, 163, 0, INK)
    p.box(246, 173, 286, 192, 4, None, INK, 2.5)
    p.box(286, 178, 291, 187, 1, INK)
    for i in range(5):
        if i < 4:
            p.box(250 + i * 7, 177, 255 + i * 7, 188, 0, INK)
    img.resize((w * 2, h * 2), Image.LANCZOS).save(path)


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # 64 colours keeps the bitmap small enough for watch memory.
    img.quantize(colors=64, dither=Image.Dither.NONE).save(path, optimize=True)


XML = '<drawables>\n    <bitmap id="Background" filename="background.png" />\n</drawables>\n'

for shape, w, h in SIZES:
    folder = os.path.join(ROOT, f"resources-{shape}-{w}x{h}", "drawables")
    save(background(shape, w, h), os.path.join(folder, "background.png"))
    open(os.path.join(folder, "drawables.xml"), "w").write(XML)

icon = Image.new("RGBA", (240, 240))
d = ImageDraw.Draw(icon)
d._image = icon
whale(Pen(d, 0.5, 60 - 228 * 0.5, 60 - 306 * 0.5))
icon.resize((60, 60), Image.LANCZOS).save(os.path.join(ROOT, "resources/drawables/launcher.png"))
preview(os.path.join(ROOT, "preview.png"))
