"""Draws the runners under sports/ (36px tall, monochrome, Runner Gallery layout)."""
import json, math, os, shutil, zipfile
from PIL import Image, ImageDraw

S, H, K = 16, 36, 1.17
ROOT = "."
BALL_R = 2.7


class Cv:
    def __init__(self, w):
        self.w = w
        self.img = Image.new("L", (w * S, H * S), 0)
        self.d = ImageDraw.Draw(self.img)

    def ell(self, cx, cy, rx, ry=None, v=255):
        ry = rx if ry is None else ry
        self.d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=v)

    def line(self, x0, y0, x1, y1, w, v=255):
        self.d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=v, width=max(1, int(w * S)))
        self.ell(x0, y0, w / 2, v=v); self.ell(x1, y1, w / 2, v=v)

    def rot_ell(self, cx, cy, ra, rb, ang, v=255):
        c, s = math.cos(ang), -math.sin(ang)
        self.d.polygon([((cx + ra * math.cos(t) * c - rb * math.sin(t) * s) * S,
                         (cy + ra * math.cos(t) * s + rb * math.sin(t) * c) * S)
                        for t in [2 * math.pi * k / 48 for k in range(48)]], fill=v)

    def ball(self, x, y, trail=None):
        self.ell(x, y, BALL_R + 0.9, v=0)
        self.ell(x, y, BALL_R)
        if trail:
            tx, ty = trail
            self.line(x - tx * 4.2, y - ty * 4.2, x - tx * 7.5, y - ty * 7.5, 1.3)

    def burst(self, x, y, angles):
        for a in angles:
            r = math.radians(a)
            self.line(x + 4.4 * math.cos(r), y - 4.4 * math.sin(r), x + 7.2 * math.cos(r), y - 7.2 * math.sin(r), 1.3)

    def out(self):
        a = self.img.resize((self.w, H), Image.LANCZOS)
        o = Image.new("RGBA", (self.w, H), (0, 0, 0, 0)); o.putalpha(a)
        return o


def figure(c, base, flip, p, cap=True, glove=False, toes=(-1.8, 2.0)):
    """Chunky silhouette person. Pose coords: x forward from body centre, y down (head 9.4, ground 34.6)."""
    sg = -1 if flip else 1
    T = lambda x, y: (base + sg * x * K, 35.0 - (34.6 - y) * K)
    L = lambda x0, y0, x1, y1, w: c.line(*T(x0, y0), *T(x1, y1), w * K)
    E = lambda x, y, r, v=255: c.ell(*T(x, y), r * K, v=v)
    dx, dy = p.get("dx", 0), p.get("dy", 0)
    sh = (dx, 15.5 + dy); hip = (-0.8 + dx * 0.6, 23.0 + dy)
    (bx, bl), (fx, fl) = p["bf"], p["ff"]
    L(hip[0] - 1.0, hip[1], bx, 33.0 - bl, 3.7); L(bx, 33.3 - bl, bx + toes[0], 33.3 - bl, 2.5)
    L(hip[0] + 1.0, hip[1], fx, 33.0 - fl, 3.7); L(fx, 33.3 - fl, fx + toes[1], 33.3 - fl, 2.5)
    L(sh[0] - 0.4, sh[1] + 0.6, hip[0], hip[1] - 0.5, 7.2)
    hx, hy = -0.2 + dx * 1.3, 9.4 + dy
    E(hx, hy, 3.9)
    if cap:
        L(hx + 2.6, hy - 1.7, hx + 5.9, hy - 1.3, 1.6)
    ab = p["armB"]
    L(sh[0], sh[1] + 0.8, sh[0] + ab[0], sh[1] + 0.8 + ab[1], 3.0)
    if glove:
        E(sh[0] + ab[0], sh[1] + 0.8 + ab[1], 2.2)
    af = p["armF"]; hand = (sh[0] + af[0], sh[1] + af[1])
    if "racket" in p:
        th = math.radians(p["racket"]); ux, uy = math.cos(th), -math.sin(th)
        rc = T(hand[0] + 5.6 * ux, hand[1] + 5.6 * uy)
        ang = math.pi - th if flip else th
        c.rot_ell(*rc, 5.2 * K, 4.5 * K, ang, v=0)
        c.rot_ell(*rc, 4.3 * K, 3.6 * K, ang)
        c.rot_ell(*rc, 2.85 * K, 2.15 * K, ang, v=0)
        L(hand[0], hand[1], hand[0] + 2 * ux, hand[1] + 2 * uy, 1.9)
    L(sh[0], sh[1], hand[0], hand[1], 3.2)
    if glove:
        E(hand[0], hand[1], 2.2)
    return T


# ---------------------------------------------------------------- tennis
A, B = (1.8, 0.0), (0.0, 1.8)
R = (5.0, 6.5)
T_HAND = [R, R, R, R, R, R, (-2.0, 6.5), (-4.5, 6.0), (-5.0, 8.0), (-3.0, 8.5), (3.5, 8.5),
          (7.5, 2.5), (7.0, -2.0), (7.5, -3.0), (7.0, -2.5), (6.0, 0.0), (5.5, 4.0), R]
T_PHI = [-10, -8, -10, -8, -10, -8, 175, 190, 220, 240, 300, 10, 50, 35, 40, 30, 5, -8]
T_DX = [0, 0, 0, 0, 0, 0, 0, -0.3, -0.6, -0.8, 0.4, 1.6, 2.2, 2.4, 2.0, 1.0, 0.4, 0]
T_DY = [-.1, -.4, -.1, -.4, -.1, -.4, -.1, 0.4, 0.9, 1.2, 1.0, 0.3, -.2, -.4, -.2, -.4, -.1, -.4]
T_BF = [-3.4] * 7 + [-4.6] * 8 + [-4.2, -3.8, -3.4]
T_FF = [2.6] * 7 + [4, 4, 4, 5.5, 7, 7, 6.5, 5.5, 4.5, 3.4, 2.6]
T_LIFT = [A, B, A, B, A, B, A] + [(0, 0)] * 6 + [(.5, .5), (.2, .2), B, A, B]
TN, T_HIT = 18, 11


def tennis_pose(i):
    fa = math.radians(-25 if 3 <= i <= 10 else 215)
    return dict(dx=T_DX[i], dy=T_DY[i], armF=T_HAND[i], racket=T_PHI[i],
                armB=(6 * math.cos(fa), -6 * math.sin(fa)),
                bf=(T_BF[i], T_LIFT[i][0]), ff=(T_FF[i], T_LIFT[i][1]))


def tennis_rally():
    W, xa, xb = 100, 18.5, 81.5
    ca, cb, cy = xa + 16.2 * K, xb - 16.2 * K, 14.8       # contact points
    frames = []
    for i in range(TN):
        c = Cv(W)
        # net
        c.line(50, 23.5, 50, 35, 1.6); c.line(48.6, 23.3, 51.4, 23.3, 1.6)
        ia, ib = i, (i + TN // 2) % TN
        figure(c, xa, False, tennis_pose(ia))
        figure(c, xb, True, tennis_pose(ib))
        k = (i - T_HIT) % TN                                # frames since A's hit
        going = k < TN // 2
        t = (k % (TN // 2)) / (TN // 2)
        x = ca + (cb - ca) * t if going else cb + (ca - cb) * t
        y = cy - 9.0 * 4 * t * (1 - t)
        if t == 0:
            c.burst(x, y, (-35, 20, 75) if going else (215, 160, 105))
        sg = 1 if going else -1
        c.ball(x, y, trail=(sg * 0.85, 0.5 if t > 0.5 else -0.5) if 0 < t < 0.9 else None)
        frames.append(c.out())
    return frames


def tennis_solo():
    W, xa = 64, 21.5
    BALL = [None, None, None, (52, 7), (49.7, 8.5), (47.4, 10), (45.1, 11.5), (42.9, 13), (40.8, 14.3),
            (38.7, 15.5), (36.8, 16.5), (34.8, 17.3), (40.5, 11.5), (46.5, 7), (52, 3.5), None, None, None]
    frames = []
    for i in range(TN):
        c = Cv(W)
        T = figure(c, xa, False, tennis_pose(i))
        if BALL[i]:
            x, y = T(BALL[i][0] - 19, BALL[i][1])
            if i == T_HIT:
                c.line(*T(8.5, 27.0), *T(11.4, 22.6), 1.4); c.line(*T(10.8, 27.6), *T(12.8, 24.6), 1.3)
                c.burst(x, y, (-35, 20, 75))
            c.ball(x, y, trail=(0.8, -0.6) if i in (12, 13, 14) else None)
        frames.append(c.out())
    return frames


# ---------------------------------------------------------------- soccer
SN = 16
IA = dict(dy=-.1, bf=(-3.4, 1.6), ff=(2.6, 0), armF=(2.5, 6.5), armB=(-2.5, 6.0))
IB = dict(dy=-.4, bf=(-3.4, 0), ff=(2.6, 1.6), armF=(2.0, 6.5), armB=(-2.0, 6.0))
STRIKER = [IA, IB, IA, IB,
           dict(dx=-.3, dy=.2, ff=(3.5, 0), bf=(-6.0, 2.5), armF=(5, 3), armB=(-5, 4)),
           dict(dx=-.8, dy=.4, ff=(3.5, 0), bf=(-8.5, 7.0), armF=(6, .5), armB=(-6, 3)),
           dict(dx=.3, dy=.2, ff=(3.5, 0), bf=(8.0, 2.5), armF=(-4, 4), armB=(5, 3)),
           dict(dx=-1.0, dy=-.2, ff=(3.5, 0), bf=(10.5, 9.0), armF=(-5, 3), armB=(4, 2)),
           dict(dx=-.6, dy=0, ff=(3.5, 0), bf=(9.0, 5.0), armF=(-4, 4.5), armB=(3, 4)),
           dict(dx=0, dy=0, ff=(3.2, 0), bf=(4.5, 0.5), armF=(1, 6.5), armB=(-1, 6)),
           IA, IB, IA, IB, IA, IB]
KA = dict(dy=2.2, bf=(-5.5, 0), ff=(5, 0), armF=(6, 3), armB=(4.5, 5.5))
KB = dict(dy=2.7, bf=(-5.5, 0), ff=(5, 0), armF=(6, 3.4), armB=(4.5, 5.9))
KEEPER = [KA, KB, KA, KB, KA, KB, KA, KB,
          dict(dy=1.5, bf=(-5.5, 0), ff=(5, 0), armF=(7, 1), armB=(6.5, 3.5)),
          dict(dx=.5, dy=1.0, bf=(-5.5, 0), ff=(5.5, 0), armF=(7.5, .5), armB=(7.5, 3.5)),
          dict(dx=-.5, dy=1.6, bf=(-5.5, 0), ff=(5, 0), armF=(5.5, 2), armB=(5.5, 4.5)),
          dict(dy=2.6, bf=(-5.5, 0), ff=(5, 0), armF=(4, 7), armB=(3, 7.5)),
          dict(dx=.6, dy=3.0, bf=(-5.5, 0), ff=(5.5, 0), armF=(8, 8), armB=(4, 6)),
          KA, KB, KA]
G = 35 - BALL_R
S_BALL = [(26.5, G)] * 6 + [(28, G - .8), (40, 25), (52, 19.5), (63.2, 16.2), (66.2, 18.3), (67.4, 24.5),
                             (61, 31), (53, G), (44.5, G), (35.5, G)]


def soccer():
    W, xs, xk = 100, 16, 75
    frames = []
    for i in range(SN):
        c = Cv(W)
        # goal seen from the side: front post, short top bar, net sloping back, diagonal mesh
        poly = [(88, 4.5), (94, 4.5), (99.2, 35), (88, 35)]
        mesh = Image.new("L", c.img.size, 0); md = ImageDraw.Draw(mesh)
        for o in range(-40, 140, 4):
            md.line([(o * S, 0), ((o + 36) * S, 36 * S)], fill=255, width=int(0.8 * S))
            md.line([(o * S, 36 * S), ((o + 36) * S, 0)], fill=255, width=int(0.8 * S))
        clip = Image.new("L", c.img.size, 0)
        ImageDraw.Draw(clip).polygon([(x * S, y * S) for x, y in poly], fill=255)
        c.img.paste(255, mask=Image.composite(mesh, Image.new("L", c.img.size, 0), clip))
        c.line(88, 4.5, 88, 35, 2.2); c.line(88, 4.5, 94, 4.5, 1.8); c.line(94, 4.5, 99.2, 35, 1.4)
        figure(c, xs, False, STRIKER[i], cap=False, toes=(2.0, 2.0))
        figure(c, xk, True, KEEPER[i], cap=True, glove=True)
        x, y = S_BALL[i]
        if i == 6:
            c.burst(x, y, (-20, 30, 80))
        c.ball(x, y, trail=(0.9, -0.42) if i in (7, 8) else (-1, 0) if i in (13, 14, 15) else None)
        frames.append(c.out())
    return frames


# ---------------------------------------------------------------- output
def export(name, display, frames, ms):
    d = f"{ROOT}/sports/{name}"
    fd = f"{d}/{name}-frames"
    os.makedirs(fd, exist_ok=True)
    for i, f in enumerate(frames):
        f.save(f"{fd}/{name}-frame-{i}.png")
    with zipfile.ZipFile(f"{d}/{name}-frames.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for i in range(len(frames)):
            z.write(f"{fd}/{name}-frame-{i}.png", f"{name}-frames/{name}-frame-{i}.png")
    shutil.rmtree(fd)
    frames[0].save(f"{d}/preview.png", save_all=True, append_images=frames[1:], duration=ms, loop=0, disposal=1)
    json.dump({"author": "seo-minki (seo-minki)", "displayName": display, "type": "monochrome",
               "tags": ["fitness"]}, open(f"{d}/metadata.json", "w"), indent=2)
    # chat preview + check sheet
    Z = 4
    gf = []
    for f in frames:
        bg = Image.new("RGB", f.size, (250, 250, 250)); bg.paste(Image.new("RGB", f.size, (0, 0, 0)), mask=f.split()[3])
        gf.append(bg)
    gf[0].resize((f.width * Z, H * Z), Image.LANCZOS).save(
        f"/tmp/{name}-preview.gif", save_all=True,
        append_images=[g.resize((f.width * Z, H * Z), Image.LANCZOS) for g in gf[1:]], duration=ms, loop=0)
    cols = 4 if frames[0].width > 70 else 6
    rows = math.ceil(len(frames) / cols)
    sh = Image.new("RGB", ((f.width * Z + 6) * cols + 6, (H * Z + 6) * rows + 6), (236, 236, 236))
    for i, g in enumerate(gf):
        sh.paste(g.resize((f.width * Z, H * Z), Image.NEAREST), (6 + (i % cols) * (f.width * Z + 6), 6 + (i // cols) * (H * Z + 6)))
    sh.save(f"/tmp/{name}-sheet.png")
    print(name, len(frames), frames[0].size)


export("tennis-forehand", "Tennis Forehand", tennis_solo(), 65)
export("tennis-rally", "Tennis Rally", tennis_rally(), 65)
export("soccer-shootout", "Soccer Shootout", soccer(), 75)
