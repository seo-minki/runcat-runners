"""infinite-stairs runner: an endless staircase that keeps switching left and right; the climber hops one step per beat."""
import json, math, os, zipfile
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S, H, W = 16, 36, 60
DX, DY, FPH = 9.0, 6.0, 3                    # step offset, frames per hop
DIRS = [1, 1, -1, 1, -1, -1]                 # repeating pattern of turns (1 = right, -1 = left)
CX, FOOT = 30.0, 31.0
NAME = "infinite-stairs"
OUT = f"sports/{NAME}"            # run from the repository root


def frame(i):
    n, s = divmod(i, FPH); s /= FPH
    d = DIRS[n % len(DIRS)]
    steps = Image.new("L", (W * S, H * S), 0); ds = ImageDraw.Draw(steps)
    man = Image.new("L", (W * S, H * S), 0); dm = ImageDraw.Draw(man)

    def ell(dr, x, y, rx, ry=None):
        ry = rx if ry is None else ry
        dr.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=255)

    def line(dr, x0, y0, x1, y1, w):
        dr.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=255, width=int(w * S))
        ell(dr, x0, y0, w / 2); ell(dr, x1, y1, w / 2)

    # steps relative to the climber: camera glides from step n to step n+1 during the hop
    x, y = CX - d * DX * s, FOOT + DY * s
    pos = {0: (x, y)}
    px, py = x, y
    for k in range(1, 9):
        px += DIRS[(n + k - 1) % len(DIRS)] * DX; py -= DY
        pos[k] = (px, py)
    px, py = x, y
    for k in range(1, 3):
        px -= DIRS[(n - k) % len(DIRS)] * DX; py += DY
        pos[-k] = (px, py)
    for (sx, sy) in pos.values():
        line(ds, sx - 4.0, sy + 1.5, sx + 4.0, sy + 1.5, 2.8)

    # climber: hop arc, crouch on landing, legs split in the air
    air = math.sin(math.pi * s)
    fy = FOOT - 3.8 * air
    crouch = 0.9 if s == 0 else 0
    by = fy - 5.6 + crouch                               # hip
    split = 1.2 + 1.6 * air
    line(dm, CX - 1.0, by, CX - d * split, fy - 1.0 - 0.6 * air, 2.4)      # trailing leg
    line(dm, CX + 1.0, by, CX + d * (split + 0.6), fy - 1.0 - 2.2 * air, 2.4)      # leading leg
    line(dm, CX, by - 0.6, CX + d * 0.4, by - 2.6, 4.8)                           # body
    hx, hy = CX + d * 0.8, by - 7.6
    ell(dm, hx, hy, 3.9)
    line(dm, hx + d * 2.2, hy - 1.3, hx + d * 5.0, hy - 0.9, 1.5)                 # cap visor shows the facing
    up = 3.0 * air

    halo = man.filter(ImageFilter.MaxFilter(2 * int(1.0 * S) + 1))
    ImageDraw.Draw(halo).rectangle([0, int((fy + 0.2) * S), W * S, H * S], fill=0)   # keep the step under the feet whole
    full = ImageChops.lighter(ImageChops.subtract(steps, halo), man)
    a = full.resize((W, H), Image.LANCZOS)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o.putalpha(a)
    return o


frames = [frame(i) for i in range(len(DIRS) * FPH)]
os.makedirs(OUT, exist_ok=True)
with zipfile.ZipFile(f"{OUT}/{NAME}-frames.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for i, f in enumerate(frames):
        tmp = f"{OUT}/{NAME}-frame-{i}.png"
        f.save(tmp)
        z.write(tmp, f"{NAME}-frames/{NAME}-frame-{i}.png")
        os.remove(tmp)
frames[0].save(f"{OUT}/preview.png", save_all=True, append_images=frames[1:], duration=80, loop=0, disposal=1)
json.dump({"author": "seo-minki (seo-minki)", "displayName": "Infinite Stairs", "type": "monochrome",
           "tags": ["fitness"]}, open(f"{OUT}/metadata.json", "w"), indent=2)
print(NAME, len(frames), frames[0].size)
