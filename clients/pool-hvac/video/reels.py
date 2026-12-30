"""Pool Heating & Air motion-graphic Reels (1080x1920). Brand: black, red, white, Roboto, logo as-is.
Usage: python3 reels.py <furnace|builders|team> frames   -> preview PNGs
       python3 reels.py <furnace|builders|team> render   -> mp4 + thumbnail
"""
import sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/claude/pool-video"
W, H, FPS = 1080, 1920, 30
BLACK, RED, WHITE = (0, 0, 0), (255, 0, 0), (255, 255, 255)
GRAY, LIGHT = (205, 205, 205), (242, 242, 242)
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"
_fc = {}


def font(sz, wt=900):
    k = (sz, wt)
    if k not in _fc:
        f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([wt, 100]); _fc[k] = f
    return _fc[k]


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k


# ---------------------------------------------------------------- vector canvas (2x supersampled)
AW, AH, SS = 756, 560, 2


class Art:
    def __init__(self):
        self.im = Image.new("RGBA", (AW * SS, AH * SS), (255, 255, 255, 0))
        self.d = ImageDraw.Draw(self.im)

    def s(self, pts): return [(x * SS, y * SS) for x, y in pts]

    def rr(self, box, r=12, fill=None, outline=None, w=8):
        self.d.rounded_rectangle([v * SS for v in box], radius=r * SS, fill=fill, outline=outline, width=int(w * SS) if outline else 0)

    def circle(self, c, r, fill=None, outline=None, w=8):
        self.d.ellipse([(c[0] - r) * SS, (c[1] - r) * SS, (c[0] + r) * SS, (c[1] + r) * SS], fill=fill, outline=outline,
                       width=int(w * SS) if outline else 0)

    def line(self, pts, fill=BLACK, w=8, cap=True):
        p = self.s(pts)
        self.d.line(p, fill=fill, width=int(w * SS), joint="curve")
        if cap:
            r = w * SS / 2
            for x, y in (p[0], p[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def poly(self, pts, fill=None, outline=None, w=8):
        if fill: self.d.polygon(self.s(pts), fill=fill)
        if outline: self.line(list(pts) + [pts[0], pts[1]], fill=outline, w=w, cap=False)

    def arc(self, c, r, a0, a1, fill, w):
        self.d.arc([(c[0] - r) * SS, (c[1] - r) * SS, (c[0] + r) * SS, (c[1] + r) * SS], a0, a1, fill=fill, width=int(w * SS))

    def text(self, c, s, sz, fill=BLACK, wt=900, anchor="mm"):
        self.d.text((c[0] * SS, c[1] * SS), s, font=font(int(sz * SS), wt), fill=fill, anchor=anchor)

    def out(self): return self.im.reduce(SS)


def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3 * p0[0] + 3*u*u*t * p1[0] + 3*u*t*t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3*u*u*t * p1[1] + 3*u*t*t * p2[1] + t**3 * p3[1]))
    return out


def flame(a, cx, base, h, w, t, color=RED, inner=WHITE):
    j = math.sin(t * 13) * 0.06 + math.sin(t * 7.3) * 0.05
    hh = h * (1 + j); lean = math.sin(t * 9) * w * 0.12
    tip = (cx + lean, base - hh)
    pts = bez((cx, base), (cx - w * 0.72, base), (cx - w * 0.62, base - hh * 0.46), (cx - w * 0.22, base - hh * 0.62))
    pts += bez((cx - w * 0.22, base - hh * 0.62), (cx - w * 0.06, base - hh * 0.70), (cx - w * 0.04, base - hh * 0.82), tip)
    pts += bez(tip, (cx + w * 0.20, base - hh * 0.74), (cx + w * 0.70, base - hh * 0.50), (cx + w * 0.46, base - hh * 0.18))
    pts += bez((cx + w * 0.46, base - hh * 0.18), (cx + w * 0.36, base - hh * 0.02), (cx + w * 0.18, base), (cx, base))
    a.poly(pts, fill=color)
    if inner:
        ih = hh * 0.44
        q = bez((cx, base - 4), (cx - w * 0.34, base - 6), (cx - w * 0.22, base - ih * 0.7), (cx + lean * 0.4, base - ih))
        q += bez((cx + lean * 0.4, base - ih), (cx + w * 0.24, base - ih * 0.6), (cx + w * 0.34, base - 6), (cx, base - 4))
        a.poly(q, fill=inner)


def check(a, c, r, k):
    a.circle(c, r * back(clamp(k * 2)), fill=RED)
    k2 = clamp((k - 0.3) / 0.6)
    if k2 <= 0: return
    p = [(c[0] - r * .46, c[1] + r * .02), (c[0] - r * .12, c[1] + r * .36), (c[0] + r * .50, c[1] - r * .30)]
    if k2 < 0.45:
        m = k2 / 0.45; q = [p[0], (lerp(p[0][0], p[1][0], m), lerp(p[0][1], p[1][1], m))]
    else:
        m = (k2 - 0.45) / 0.55; q = [p[0], p[1], (lerp(p[1][0], p[2][0], m), lerp(p[1][1], p[2][1], m))]
    a.line(q, fill=WHITE, w=r * .22)


def thermostat(a, c, r, temp, frac, col=RED):
    a.circle(c, r, fill=WHITE, outline=BLACK, w=12)
    a.arc(c, r - 26, 135, 405, GRAY, 16)
    a.arc(c, r - 26, 135, 135 + 270 * clamp(frac, 0.02, 1), col, 16)
    a.text((c[0], c[1] - 4), f"{int(round(temp))}\u00b0", r * 0.62)


def snowflake(a, c, r, rot, col=BLACK, w=9):
    for i in range(6):
        ang = rot + i * math.pi / 3; dx, dy = math.cos(ang), math.sin(ang)
        a.line([c, (c[0] + dx * r, c[1] + dy * r)], fill=col, w=w)
        m = (c[0] + dx * r * .58, c[1] + dy * r * .58)
        for s in (-1, 1):
            b = ang + s * math.pi / 4
            a.line([m, (m[0] + math.cos(b) * r * .28, m[1] + math.sin(b) * r * .28)], fill=col, w=w)


def fan(a, c, r, rot, ring=BLACK):
    a.circle(c, r, fill=WHITE, outline=ring, w=10)
    for i in range(3):
        ang = rot + i * 2 * math.pi / 3
        pts = bez(c, (c[0] + math.cos(ang - .5) * r * .5, c[1] + math.sin(ang - .5) * r * .5),
                  (c[0] + math.cos(ang - .1) * r * .95, c[1] + math.sin(ang - .1) * r * .95),
                  (c[0] + math.cos(ang + .35) * r * .78, c[1] + math.sin(ang + .35) * r * .78))
        pts += bez(pts[-1], (c[0] + math.cos(ang + .8) * r * .6, c[1] + math.sin(ang + .8) * r * .6),
                   (c[0] + math.cos(ang + .7) * r * .2, c[1] + math.sin(ang + .7) * r * .2), c)
        a.poly(pts, fill=BLACK)
    a.circle(c, r * .16, fill=RED)


# ---------------------------------------------------------------- scenes art
def art_furnace(t):
    a = Art()
    # furnace cabinet + duct
    a.rr((150, 40, 270, 130), 8, fill=LIGHT, outline=BLACK, w=10)
    a.rr((80, 120, 340, 520), 20, fill=WHITE, outline=BLACK, w=12)
    for y in (160, 188, 216):
        a.line([(125, y), (295, y)], w=10)
    a.rr((125, 270, 295, 450), 16, fill=BLACK)
    sput = 1.0 if t < 1.0 else (0.45 + 0.4 * abs(math.sin(t * 5.3)) * (1 if int(t * 6) % 4 else 0.25))
    flame(a, 210, 432, 140 * sput, 110 * (0.75 + 0.25 * sput), t)
    a.line([(125, 485), (295, 485)], w=10)
    # thermostat dropping
    k = ease((t - 0.5) / 2.4)
    thermostat(a, (535, 340), 135, lerp(70, 61, k), lerp(0.66, 0.22, k))
    snowflake(a, (680, 180), 34, t * 0.8, col=GRAY, w=7)
    snowflake(a, (420, 480), 24, -t, col=GRAY, w=6)
    # warning
    p = back((t - 0.7) / 0.45)
    if p > 0:
        cx, cy = 500 + math.sin(t * 28) * 5 * clamp(1.9 - t), 105
        s = 78 * p
        a.poly([(cx, cy - s), (cx + s * 1.08, cy + s * .82), (cx - s * 1.08, cy + s * .82)], fill=RED, outline=RED, w=18 * p)
        a.line([(cx, cy - s * .36), (cx, cy + s * .24)], fill=WHITE, w=16 * p)
        a.circle((cx, cy + s * .55), 10 * p, fill=WHITE)
    return a.out()


def art_checklist(t):
    a = Art()
    rows = ["Heating repair & installation", "Honest diagnostics", "Done right the first time"]
    for i, s in enumerate(rows):
        t0 = 0.35 + i * 0.75; k = ease((t - t0) / 0.4)
        if k <= 0: continue
        y = 100 + i * 170; dx = (1 - k) * 80
        a.rr((10 + dx, y - 68, 746 + dx, y + 68), 34, fill=WHITE, outline=BLACK, w=7)
        check(a, (90 + dx, y), 42, clamp((t - t0 - 0.15) / 0.7))
        a.text((158 + dx, y), s, 41, wt=800, anchor="lm")
    return a.out()


def house_outline(a, x0, x1, eave, base, peak, roof=RED):
    cx = (x0 + x1) / 2
    a.rr((x0, eave, x1, base), 6, fill=WHITE, outline=BLACK, w=12)
    a.poly([(x0 - 55, eave + 8), (cx, peak), (x1 + 55, eave + 8)], fill=roof)
    a.line([(x0 - 55, eave + 8), (cx, peak), (x1 + 55, eave + 8)], w=14)
    a.line([(x0 - 55, eave + 8), (x1 + 55, eave + 8)], w=12)


def art_warm(t):
    a = Art()
    house_outline(a, 110, 500, 230, 520, 40)
    k = ease((t - 0.5) / 2.2)
    for wx in (150, 375):
        a.rr((wx, 270, wx + 85, 355), 8, fill=(255, int(lerp(255, 214, k)), int(lerp(255, 214, k))), outline=BLACK, w=9)
        a.line([(wx + 42, 270), (wx + 42, 355)], w=6, cap=False); a.line([(wx, 312), (wx + 85, 312)], w=6, cap=False)
    a.rr((262, 390, 348, 520), 8, fill=BLACK)
    a.circle((330, 458), 7, fill=WHITE)
    # warm air rising from vents
    for j, x in enumerate((172, 212, 396, 436)):
        ph = (t * 0.75 + j * 0.23) % 1.0
        y = 505 - ph * 95
        pts = [(x + math.sin(i / 3 + t * 4 + j) * 9, y - i * 5) for i in range(12)]
        if t > 0.6: a.line(pts, fill=RED, w=8)
    a.rr((150, 505, 235, 520), 4, fill=BLACK); a.rr((375, 505, 460, 520), 4, fill=BLACK)
    thermostat(a, (640, 390), 105, lerp(61, 70, k), lerp(0.22, 0.66, k))
    return a.out()


def art_building(t):
    a = Art()
    for x in range(0, 757, 54):
        a.line([(x, 0), (x, 540)], fill=(228, 228, 228), w=2, cap=False)
    for y in range(0, 541, 54):
        a.line([(0, y), (756, y)], fill=(228, 228, 228), w=2, cap=False)
    k = ease(t / 0.45)
    a.rr((lerp(-700, 90, k), 484, lerp(-124, 666, k), 522), 8, fill=BLACK)
    xs = [130 + i * 62 for i in range(9)]
    for i, x in enumerate(xs):
        g = back((t - 0.35 - i * 0.09) / 0.35)
        if g > 0: a.line([(x, 482), (x, 482 - 232 * g)], w=14)
    g = ease((t - 1.3) / 0.3)
    if g > 0: a.line([(118, 244), (lerp(118, 638, g), 244)], w=18)
    d = ease((t - 1.55) / 0.5)
    if d > 0:
        off = -(1 - d) * 260
        al = [(75, 236 + off), (378, 40 + off), (681, 236 + off)]
        if t > 2.35:
            r = ease((t - 2.35) / 0.5)
            a.poly(al, fill=(255, int(255 * (1 - r)), int(255 * (1 - r))))
        a.line(al + [al[0]], w=16)
        if t <= 2.35:
            a.line([(378, 40 + off), (378, 236 + off)], w=10)
            a.line([(228, 137 + off), (378, 236 + off), (528, 137 + off)], w=10)
    s = ease((t - 2.7) / 0.4)
    if s > 0:
        a.rr((130, 250, 626, lerp(250, 482, s)), 2, fill=WHITE, outline=BLACK, w=12)
    if t > 3.05:
        p = back((t - 3.05) / 0.35)
        for wx in (215, 541):
            a.rr((wx - 45 * p, 350 - 45 * p, wx + 45 * p, 350 + 45 * p), 8, fill=LIGHT, outline=BLACK, w=9)
        a.rr((333, 482 - 150 * p, 423, 482), 8, fill=RED)
    return a.out()


def art_install(t):
    a = Art()
    house_outline(a, 90, 500, 200, 520, 30, roof=WHITE)
    a.line([(95, 370), (495, 370)], w=10)
    # furnace inside, ductwork drawing out
    a.rr((125, 390, 225, 512), 10, fill=WHITE, outline=BLACK, w=9)
    flame(a, 175, 488, 62, 48, t)
    path = [(175, 390), (175, 270), (440, 270)]
    g = ease((t - 0.4) / 1.1)
    if g > 0:
        total = 120 + 265; L = g * total
        pts = [path[0]]
        if L <= 120: pts.append((175, 390 - L))
        else: pts += [(175, 270), (175 + (L - 120), 270)]
        a.line(pts, fill=BLACK, w=34)
        a.line(pts, fill=LIGHT, w=18)
    for i, vx in enumerate((300, 420)):
        if t > 1.2 + i * 0.25:
            a.rr((vx - 26, 286, vx + 26, 304), 4, fill=BLACK)
            for j in range(3):
                ph = (t * 1.1 + j / 3) % 1.0; y = 314 + ph * 40
                a.line([(vx - 20, y), (vx, y + 12), (vx + 20, y)], fill=RED, w=7)
    # outdoor condenser
    p = back((t - 0.9) / 0.45)
    if p > 0:
        cx, by = 630, 520
        a.rr((cx - 105 * p, by - 210 * p, cx + 105 * p, by), 16, fill=LIGHT, outline=BLACK, w=12)
        fan(a, (cx, by - 108 * p), 74 * p, t * 7)
    h = ease((t - 1.6) / 0.5)
    if h > 0:
        a.line([(526, 470), (lerp(526, 470, h), 470)], fill=RED, w=10)
        a.line([(526, 440), (lerp(526, 430, h), 440), (lerp(526, 430, h), 470)], fill=BLACK, w=8)
    snowflake(a, (694, 118), 42, t * 0.9, col=BLACK, w=8)
    flame(a, 624, 186, 96, 70, t)
    return a.out()


def art_done(t):
    a = Art()
    k = ease((t - 0.2) / 1.5)
    thermostat(a, (378, 270), 250, lerp(61, 70, k), lerp(0.18, 0.72, k))
    p = clamp((t - 1.5) / 0.7)
    if p > 0: check(a, (575, 440), 86, p)
    return a.out()


def badge(a, cx, cy, label, p, icon):
    if p <= 0: return
    r = 108 * p
    a.circle((cx, cy), r, fill=WHITE, outline=BLACK, w=12)
    if p > 0.8:
        icon(cx, cy)
        a.text((cx, cy + 165), label, 29 if len(label) > 9 else 34, wt=900)


def art_services(t):
    a = Art()
    badge(a, 122, 190, "HEATING", back((t - 0.35) / 0.45), lambda x, y: flame(a, x, y + 62, 132, 100, t))
    badge(a, 378, 190, "COOLING", back((t - 1.15) / 0.45), lambda x, y: snowflake(a, (x, y), 70, t * 0.9, w=11))

    def fridge(x, y):
        a.rr((x - 42, y - 70, x + 42, y + 70), 12, fill=WHITE, outline=BLACK, w=10)
        a.line([(x - 40, y - 14), (x + 40, y - 14)], w=9, cap=False)
        a.line([(x - 22, y - 48), (x - 22, y - 32)], fill=RED, w=9)
        a.line([(x - 22, y + 6), (x - 22, y + 40)], fill=RED, w=9)

    badge(a, 634, 190, "REFRIGERATION", back((t - 1.95) / 0.45), fridge)
    g = ease((t - 2.6) / 0.6)
    if g > 0:
        a.line([(378 - 330 * g, 450), (378 + 330 * g, 450)], fill=RED, w=12)
    q = ease((t - 2.9) / 0.4)
    if q > 0:
        a.text((378, 505 + (1 - q) * 20), "Thomson \u2022 Augusta \u2022 CSRA", 40, wt=700, fill=(0, 0, 0, int(255 * q)))
    return a.out()


def art_clock(t):
    a = Art()
    c = (300, 280)
    a.circle(c, 235, fill=WHITE, outline=BLACK, w=16)
    for i in range(12):
        ang = i * math.pi / 6
        a.line([(c[0] + math.cos(ang) * 188, c[1] + math.sin(ang) * 188), (c[0] + math.cos(ang) * 206, c[1] + math.sin(ang) * 206)], w=10)
    turn = ease(t / 2.6)
    m = -math.pi / 2 + turn * math.pi * 6; h = -math.pi / 2 + lerp(0.0, 0.75, turn) * 2 * math.pi
    a.line([c, (c[0] + math.cos(h) * 112, c[1] + math.sin(h) * 112)], w=22)
    a.line([c, (c[0] + math.cos(m) * 168, c[1] + math.sin(m) * 168)], fill=RED, w=14)
    a.circle(c, 20, fill=BLACK)
    p = back((t - 0.8) / 0.5)
    if p > 0:
        a.circle((640, 120), 82 * p, fill=BLACK)
        a.circle((672, 96), 70 * p, fill=WHITE)
    for i, (x, y) in enumerate(((565, 250), (710, 260), (620, 330))):
        s = back((t - 1.1 - i * 0.2) / 0.4) * (0.85 + 0.15 * math.sin(t * 6 + i * 2))
        if s > 0:
            a.line([(x - 20 * s, y), (x + 20 * s, y)], fill=RED, w=8); a.line([(x, y - 20 * s), (x, y + 20 * s)], fill=RED, w=8)
    return a.out()


def pin(a, x, y, p, label):
    if p <= 0: return
    r = 62 * p; cy = y - 118 * p
    a.poly([(x - r * .86, cy + r * .5), (x + r * .86, cy + r * .5), (x, y)], fill=RED)
    a.circle((x, cy), r, fill=RED)
    a.circle((x, cy), r * .40, fill=WHITE)
    if p > 0.8: a.text((x, y + 52), label, 46)


def art_map(t):
    a = Art()
    for i, r in enumerate((250, 180, 110)):
        k = ease((t - 0.1 - i * 0.15) / 0.6)
        if k > 0: a.circle((378, 270), r * k + 6 * math.sin(t * 2 + i), outline=LIGHT, w=14)
    g = ease((t - 0.8) / 1.0)
    pts = bez((185, 320), (300, 190), (450, 430), (575, 320), 60)
    n = int(g * 60)
    for i in range(0, n, 4):
        a.line(pts[i:i + 3] if len(pts[i:i + 3]) > 1 else pts[i:i + 2], fill=BLACK, w=10)
    pin(a, 150, 340, back((t - 0.45) / 0.5), "Thomson")
    pin(a, 610, 340, back((t - 1.55) / 0.5), "Augusta")
    p = back((t - 2.0) / 0.45)
    if p > 0:
        a.rr((378 - 190 * p, 500 - 45 * p, 378 + 190 * p, 500 + 45 * p), 45 * p, fill=BLACK)
        if p > 0.8: a.text((378, 500), "and the CSRA", 42, fill=WHITE, wt=800)
    return a.out()


# ---------------------------------------------------------------- layout
logo_full = Image.open(f"{ROOT}/assets/logo.png").convert("RGBA")
logo_full = logo_full.crop(logo_full.getbbox())


def logo_at(w):
    return logo_full.resize((w, int(logo_full.height * w / logo_full.width)), Image.LANCZOS)


LOGO_TOP_W, LOGO_TOP_Y = 380, 282
LOGO_SMALL = logo_at(LOGO_TOP_W)
MAXW = 752


def background():
    bg = Image.new("RGBA", (W, H), WHITE + (255,))
    d = ImageDraw.Draw(bg)
    d.ellipse((-420, 1560, 1500, 2900), fill=(246, 246, 246, 255))
    d.rectangle((0, 0, W, 20), fill=RED + (255,))
    d.rectangle((0, H - 20, W, H), fill=RED + (255,))
    return bg


BG = background()


def text_img(s, sz, color, wt=900, maxw=MAXW):
    f = font(sz, wt)
    while f.getbbox(s)[2] - f.getbbox(s)[0] > maxw and sz > 30:
        sz -= 2; f = font(sz, wt)
    bb = f.getbbox(s); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (bb[2] - bb[0] + 8, asc + desc + 8), (255, 255, 255, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4), s, font=f, fill=color + (255,))
    return im, sz


def put(fr, im, cx, y, alpha=1.0, dx=0, dy=0):
    if alpha <= 0.003: return
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    fr.alpha_composite(im, (int(cx - im.width / 2 + dx), int(y + dy)))


class Scene:
    def __init__(self, dur, head, art, sub=(), red_line=1, art_y=830):
        self.dur, self.art, self.art_y = dur, art, art_y
        sz = min(text_img(h, 100, BLACK)[1] for h in head)
        self.head = [text_img(h, sz, RED if i == red_line else BLACK)[0] for i, h in enumerate(head)]
        self.lh = int(sz * 1.08)
        self.sub = [text_img(s, 44, BLACK, 700)[0] for s in sub]

    def frame(self, t, last=False):
        fr = BG.copy()
        put(fr, LOGO_SMALL, W / 2, LOGO_TOP_Y)
        x = 0 if last else ease(1 - (self.dur - t) / 0.28) if t > self.dur - 0.28 else 0
        out_a, out_dx = 1 - x, -90 * x
        for i, im in enumerate(self.head):
            k = ease((t - 0.03 - i * 0.14) / 0.35)
            put(fr, im, W / 2, 570 + i * self.lh, alpha=k * out_a, dx=out_dx, dy=(1 - k) * 45)
        k = clamp((t - 0.12) / 0.45)
        if k > 0:
            art = self.art(t)
            sc = lerp(0.84, 1.0, back(k))
            if abs(sc - 1) > 0.002:
                art = art.resize((int(AW * sc), int(AH * sc)), Image.BILINEAR)
            put(fr, art, W / 2, self.art_y + (AH - art.height) / 2, alpha=ease(k * 1.6) * out_a, dx=out_dx)
        for i, im in enumerate(self.sub):
            k = ease((t - 1.0 - i * 0.12) / 0.4)
            put(fr, im, W / 2, 1420 + i * 56, alpha=k * out_a, dx=out_dx, dy=(1 - k) * 30)
        return fr.convert("RGB")


class EndCard:
    def __init__(self, dur, tag):
        self.dur = dur
        self.tag = text_img(tag, 58, BLACK, 900)[0]
        self.site = text_img("poolheatingandair.com", 52, BLACK, 800)[0]
        self.serv = text_img("Serving Augusta, Thomson & the CSRA", 40, BLACK, 600)[0]
        f = font(64, 900); s = "Call 706-597-1643"; bb = f.getbbox(s)
        pw, ph = bb[2] - bb[0] + 110, 140
        pill = Image.new("RGBA", (pw * 2, ph * 2), (255, 0, 0, 0))
        d = ImageDraw.Draw(pill)
        d.rounded_rectangle((0, 0, pw * 2 - 1, ph * 2 - 1), radius=ph, fill=RED + (255,))
        d.text((pw, ph), s, font=font(128, 900), fill=WHITE + (255,), anchor="mm")
        self.pill = pill.reduce(2)

    def frame(self, t, last=True):
        fr = BG.copy()
        k = ease(t / 0.6)
        lw = int(lerp(LOGO_TOP_W, 720, k))
        lg = logo_at(lw) if lw != LOGO_TOP_W else LOGO_SMALL
        put(fr, lg, W / 2, lerp(LOGO_TOP_Y, 370, k))
        a = ease((t - 0.45) / 0.4)
        put(fr, self.tag, W / 2, 900, alpha=a, dy=(1 - a) * 35)
        p = back((t - 0.75) / 0.5)
        if p > 0:
            sc = lerp(0.7, 1.0, p) * (1 + 0.025 * math.sin(max(0, t - 1.4) * 4.2))
            pim = self.pill.resize((int(self.pill.width * sc), int(self.pill.height * sc)), Image.LANCZOS)
            put(fr, pim, W / 2, 1075 - (pim.height - self.pill.height) / 2, alpha=ease((t - 0.75) / 0.3))
        b = ease((t - 1.15) / 0.4)
        put(fr, self.site, W / 2, 1275, alpha=b, dy=(1 - b) * 25)
        c = ease((t - 1.4) / 0.4)
        put(fr, self.serv, W / 2, 1385, alpha=c, dy=(1 - c) * 25)
        return fr.convert("RGB")


VIDEOS = {
    "furnace": dict(music="furnace.mp3", file="pool-2027-01-04-furnace-reel", scenes=lambda: [
        Scene(4.0, ["FURNACE", "ACTING UP?"], art_furnace),
        Scene(4.4, ["GET HONEST", "ANSWERS."], art_checklist),
        Scene(3.9, ["GET THE HEAT", "BACK ON."], art_warm, sub=["Heating repair and installation"]),
        EndCard(4.7, "Heating repair done right")]),
    "builders": dict(music="builders.mp3", file="pool-2027-01-12-builders-reel", scenes=lambda: [
        Scene(4.5, ["BUILDING A HOME", "IN THE CSRA?"], art_building),
        Scene(4.5, ["HVAC", "INSTALLATION"], art_install, sub=["For quality, local home builders"]),
        Scene(3.5, ["DONE RIGHT", "THE FIRST TIME."], art_done),
        EndCard(4.5, "New construction HVAC")]),
    "team": dict(music="team.mp3", file="pool-2027-01-19-one-team-reel", scenes=lambda: [
        Scene(4.8, ["ONE LOCAL", "TEAM."], art_services),
        Scene(3.9, ["AFTER-HOURS", "& WEEKENDS"], art_clock, sub=["Emergency service"]),
        Scene(3.8, ["CLOSE TO", "HOME."], art_map),
        EndCard(4.5, "Heating \u2022 Cooling \u2022 Refrigeration")]),
}


def main():
    name, mode = sys.argv[1], sys.argv[2]
    V = VIDEOS[name]; scenes = V["scenes"]()
    out = f"{ROOT}/build/{name}"; os.makedirs(out, exist_ok=True)
    if mode == "frames":
        shots = [sc.frame(sc.dur - 0.6, last=i == len(scenes) - 1) for i, sc in enumerate(scenes)]
        sheet = Image.new("RGB", (540 * len(shots) + 12 * (len(shots) - 1), 960), (90, 90, 90))
        for i, s in enumerate(shots):
            sheet.paste(s.resize((540, 960), Image.LANCZOS), (i * 552, 0))
        sheet.save(f"{out}/sheet.png"); print(f"{out}/sheet.png"); return
    parts = []
    for i, sc in enumerate(scenes):
        part = f"{out}/s{i}.mp4"; tmp = f"{out}/s{i}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                              "-pix_fmt", "yuv420p", "-profile:v", "high", tmp], stdin=subprocess.PIPE)
        for n in range(int(round(sc.dur * FPS))):
            p.stdin.write(sc.frame(n / FPS, last=i == len(scenes) - 1).tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit("ffmpeg failed")
        os.replace(tmp, part); parts.append(part)
    lst = f"{out}/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    silent = f"{out}/silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    dur = sum(int(round(s.dur * FPS)) for s in scenes) / FPS
    final = f"{ROOT}/build/{V['file']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-ss", "0.3", "-t", str(dur), "-i", f"{ROOT}/assets/{V['music']}",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af",
                    f"afade=t=in:st=0:d=0.3,afade=t=out:st={dur - 1.8}:d=1.8,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.7:attack=1:release=50:level=false,aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", str(dur), "-movflags", "+faststart", final], check=True)
    thumb = final.replace(".mp4", "_thumb.jpg")
    scenes[0].frame(scenes[0].dur - 0.6).save(thumb, quality=92)
    print("done", final, thumb, f"{dur:.2f}s")


if __name__ == "__main__":
    main()
