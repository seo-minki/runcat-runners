"""drummer runner: drummer seen from the front behind the kit; hands alternate between hi-hat and crash, kick on beats 1 and 3."""
import json, math, os, zipfile
from PIL import Image, ImageDraw

S, H, W = 16, 36, 60
N = 16                                       # one bar: hi-hat on 0/4/8/12, crash on 2/6/10/14, kick on 0/8
CX = 30.0
ARM, STICK, STICK_W = 5.5, 7.5, 1.3
NAME = "drummer"
OUT = f"music/{NAME}"             # run from the repository root

# per-hand keyframes by frames since the hit, in mirrored coords (x = distance out from the body centre):
# (hand x, hand y, stick angle above horizontal)
HIHAT = [(9.7, 13.8, -25), (9.7, 13.0, -8), (9.5, 8.0, 55), (9.8, 10.5, 25)]
CRASH = [(9.0, 12.2, 5), (9.0, 11.6, 18), (9.3, 7.8, 58), (9.3, 9.6, 35)]
WOBBLE = [10, -5, 2, 0]                      # crash tilt after a hit, degrees


def frame(i):
    img = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(img)

    def ell(x, y, r, v=255):
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=v)

    def line(x0, y0, x1, y1, w, v=255):
        d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=v, width=max(1, int(w * S)))
        ell(x0, y0, w / 2, v); ell(x1, y1, w / 2, v)

    def arm(sg, sy, key):
        sx = 3.8
        hx, hy, ang = key
        dist = min(math.hypot(hx - sx, hy - sy), 2 * ARM - 0.01)
        base = math.atan2(hy - sy, hx - sx)
        off = math.acos(dist / (2 * ARM))
        ex, ey = sx + ARM * math.cos(base + off), sy + ARM * math.sin(base + off)   # elbow hangs down
        X = lambda x: CX + sg * x
        line(X(sx), sy, X(ex), ey, 3.0); line(X(ex), ey, X(hx), hy, 3.0)
        a = math.radians(ang)
        line(X(hx), hy, X(hx + STICK * math.cos(a)), hy - STICK * math.sin(a), STICK_W)
        ell(X(hx), hy, 1.9)

    kl, kr = i % 4, (i - 2) % 4                                  # frames since the hi-hat / crash hit
    kick = i % 8 == 0
    accent = i in (14, 15)                                       # big crash closes the bar
    bob = (0.8, 0.4, 0.0, 0.0)[i % 4]
    sway = (0.7, 0.4, -0.7, -0.4)[i % 4]                         # head leans toward the hand that just hit

    # hi-hat (left) and crash (right) on their stands
    hx, top = CX - 21.0, 18.3 + (0.7 if kl == 0 else 0)
    line(hx - 5.5, top, hx + 5.5, top, 1.5); line(hx - 4.6, 20.5, hx + 4.6, 20.5, 1.3)
    line(hx, 21.2, hx, 34.0, 1.3); line(hx - 2.6, 34.6, hx + 2.6, 34.6, 1.4)
    cx, cy = CX + 21.6, 12.2
    t = math.radians(8 + WOBBLE[kr] * (1.7 if accent else 1))
    line(cx - 5.6 * math.cos(t), cy + 5.6 * math.sin(t), cx + 5.6 * math.cos(t), cy - 5.6 * math.sin(t), 1.6)
    ell(cx, cy - 0.9, 1.3)
    line(cx, cy + 0.9, cx, 34.0, 1.3); line(cx - 2.6, 34.6, cx + 2.6, 34.6, 1.4)
    if i == 14:
        for a in (50, 90, 130):
            r = math.radians(a)
            line(cx + 3.4 * math.cos(r), cy - 0.6 - 3.4 * math.sin(r), cx + 5.6 * math.cos(r), cy - 0.6 - 5.6 * math.sin(r), 1.2)

    # drummer: shoulders, body, head, arms
    sy = 12.7 + bob
    line(CX - 3.6, sy, CX + 3.6, sy, 3.4)
    line(CX, sy + 0.6, CX, 19.5, 8.2)
    ell(CX + sway, 6.3 + bob, 4.1)
    arm(-1, sy, HIHAT[kl])
    arm(1, sy, CRASH[kr])

    # bass drum in front of the body: ring, centre patch that swells on the kick, two spurs
    bx, by, br = CX, 25.6, 8.9
    ell(bx, by, br + 1.0, 0)
    ell(bx, by, br); ell(bx, by, br - 2.1, 0)
    ell(bx, by, 3.8 if kick else 2.8 if i % 8 == 1 else 2.0)
    line(bx - 6.4, by + 7.0, bx - 7.8, 34.6, 1.4); line(bx + 6.4, by + 7.0, bx + 7.8, 34.6, 1.4)

    a = img.resize((W, H), Image.LANCZOS)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o.putalpha(a)
    return o


frames = [frame(i) for i in range(N)]
os.makedirs(OUT, exist_ok=True)
with zipfile.ZipFile(f"{OUT}/{NAME}-frames.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for i, f in enumerate(frames):
        tmp = f"{OUT}/{NAME}-frame-{i}.png"
        f.save(tmp)
        z.write(tmp, f"{NAME}-frames/{NAME}-frame-{i}.png")
        os.remove(tmp)
frames[0].save(f"{OUT}/preview.png", save_all=True, append_images=frames[1:], duration=70, loop=0, disposal=1)
json.dump({"author": "seo-minki (seo-minki)", "displayName": "Drummer", "type": "monochrome",
           "tags": []}, open(f"{OUT}/metadata.json", "w"), indent=2)
print(NAME, len(frames), frames[0].size)
