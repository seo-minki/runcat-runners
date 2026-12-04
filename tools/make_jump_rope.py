"""jump-rope runner: front view, one rope turn per loop; the rope passes in front on the way down and behind on the way up."""
import json, math, os, zipfile
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S, H, W = 16, 36, 40
N = 12                                       # frames per rope turn
CX, GROUND = W / 2, 35.0
R, ROPE_W = 20.3, 1.7                       # rope reach from the hands, rope thickness
JUMP = 3.6
NAME = "jump-rope"
OUT = f"sports/{NAME}"            # run from the repository root


def frame(i):
    th = math.radians(15 + 360 * i / N)      # 0 = rope overhead, 180 = under the feet
    u = (th / (2 * math.pi)) % 1
    air = math.sin(math.pi * (u - 0.25) / 0.5) if 0.25 < u < 0.75 else 0
    j = JUMP * air                                               # lift of the whole body
    crouch = 0.9 if min(abs(u - 0.21), abs(u - 0.79)) < 0.03 else 0   # push-off and landing

    man = Image.new("L", (W * S, H * S), 0); dm = ImageDraw.Draw(man)
    rope = Image.new("L", (W * S, H * S), 0); dr = ImageDraw.Draw(rope)
    hands = Image.new("L", (W * S, H * S), 0); dh = ImageDraw.Draw(hands)

    def ell(d, x, y, r):
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)

    def line(d, x0, y0, x1, y1, w):
        d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=255, width=int(w * S))
        ell(d, x0, y0, w / 2); ell(d, x1, y1, w / 2)

    up = j - crouch                                              # body offset (feet stay planted while crouching)
    hip, sh, head = 24.2 - up, 15.2 - up, 8.5 - up
    foot = GROUND - 1.4 - j
    for sg in (-1, 1):
        kx = CX + sg * (2.4 + 1.6 * crouch)                      # knees open a little in the crouch
        line(dm, CX + sg * 2.2, hip, kx, (hip + foot) / 2, 3.6)
        line(dm, kx, (hip + foot) / 2, CX + sg * 2.5, foot, 3.6)
        line(dm, CX + sg * 2.5, foot + 0.1, CX + sg * 4.4, foot + 0.1 + 1.2 * air, 2.6)   # toes point down in the air
    line(dm, CX, sh + 0.8, CX, hip - 0.8, 7.6)                   # body
    ell(dm, CX, head, 4.2)
    hy = sh + 6.3 - 0.8 * math.cos(th)                           # wrists circle with the rope
    hx = 13.0 + 0.5 * math.sin(th)
    for sg in (-1, 1):
        line(dm, CX + sg * 3.5, sh + 0.2, CX + sg * 6.6, sh + 5.4, 3.0)
        line(dm, CX + sg * 6.6, sh + 5.4, CX + sg * hx, hy, 3.0)
        ell(dh, CX + sg * hx, hy, 2.1)

    # rope: half ellipse between the hands, flattened where it meets the ground
    b = R * math.cos(th)
    pts = []
    for k in range(65):
        t = math.pi * k / 64
        x = CX + hx * math.cos(t) * (1 + 0.42 * math.sin(t) * abs(b) / R)
        y = min(hy - b * math.sin(t), GROUND - ROPE_W / 2)
        pts.append((x * S, y * S))
    dr.line(pts, fill=255, width=int(ROPE_W * S), joint="curve")

    def halo(img):
        h = img.filter(ImageFilter.MaxFilter(2 * int(1.0 * S) + 1))
        dd = ImageDraw.Draw(h)
        for sg in (-1, 1):                                       # never cut the rope off its handles
            dd.ellipse([(CX + sg * hx - 3.2) * S, (hy - 3.2) * S, (CX + sg * hx + 3.2) * S, (hy + 3.2) * S], fill=0)
        return h

    if math.sin(th) > 0:                                         # rope coming down in front of the body
        full = ImageChops.lighter(ImageChops.subtract(man, halo(rope)), rope)
    else:                                                        # rope going up behind the body
        full = ImageChops.lighter(ImageChops.subtract(rope, halo(man)), man)
    full = ImageChops.lighter(full, hands)
    a = full.resize((W, H), Image.LANCZOS)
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
frames[0].save(f"{OUT}/preview.png", save_all=True, append_images=frames[1:], duration=60, loop=0, disposal=1)
json.dump({"author": "seo-minki (seo-minki)", "displayName": "Jump Rope", "type": "monochrome",
           "tags": ["fitness"]}, open(f"{OUT}/metadata.json", "w"), indent=2)
print(NAME, len(frames), frames[0].size)
