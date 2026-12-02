"""Presentation GIF: the nozzle camera discovering the deck (simulation).

Left: a top-down map of a simulated deck with the camera's field of view (cyan) and the nozzle (orange) moving.
Right: what the camera beside the nozzle sees at that moment. Uses sandbox.py's own renderer.

Run from the repository root (needs the hidden settings file in sandboxes/colony-picker/private/):
  uv run --with pillow python demo/make_scan_gif.py [seed]
"""
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BOX = ROOT / "sandboxes" / "colony-picker"
sys.path.insert(0, str(BOX))
import sandbox as S  # noqa: E402

cfg = json.load(open(BOX / "sandbox.json"))
var = next(v for v in cfg["variants"] if v["name"] == "nozzle_camera")
V = {**var["settings"], **json.load(open(BOX / "private" / "variants.json"))["nozzle_camera"]}
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
H = S.instances(seed, V)["hidden"]
C = S.COLOURS
K = 2.0                                     # map pixels per mm
MW, MH = int(250 * K), int(210 * K)
PW, PH = int(MH * 4 / 3), MH                # photo panel keeps the 4:3 camera shape
BAR = 54
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
F1, F2 = ImageFont.truetype(FONT, 22), ImageFont.truetype(FONT.replace(" Bold", ""), 16)


def m2p(x, y):
    return x * K, (210 - y) * K


def deck_map():
    im = Image.new("RGB", (MW, MH), C["sheet"])
    d = ImageDraw.Draw(im)
    for gx in V["grid_x_mm"]:
        d.line([m2p(gx, 0), m2p(gx, 210)], fill=C["grid"], width=1)
    for gy in V["grid_y_mm"]:
        d.line([m2p(0, gy), m2p(250, gy)], fill=C["grid"], width=1)

    def disc(x, y, r, fill):
        (a, b), (c, e) = m2p(x - r, y + r), m2p(x + r, y - r)
        d.ellipse([a, b, c, e], fill=fill)
    rx0, ry0, rx1, ry1 = V["rack"]
    d.rectangle([*m2p(rx0, ry1), *m2p(rx1, ry0)], fill=C["rack"])
    w, (hx, hy), wall = H["wash"], V["wash_half_size_mm"], V["wash_wall_mm"]
    d.rectangle([*m2p(w["xy"][0] - hx, w["xy"][1] + hy), *m2p(w["xy"][0] + hx, w["xy"][1] - hy)], fill=C["wash"])
    d.rectangle([*m2p(w["xy"][0] - hx + wall, w["xy"][1] + hy - wall), *m2p(w["xy"][0] + hx - wall, w["xy"][1] - hy + wall)],
                fill=C["ethanol"])
    for t in H["tubes"].values():
        disc(*t["xy"], V["tube_outer_radius_mm"], C["tube"])
        disc(*t["xy"], V["tube_inner_radius_mm"], C["tube_liquid"])
    disc(*H["dish"], V["dish_radius_mm"] + V["dish_wall_mm"], C["dish"])
    disc(*H["dish"], V["dish_radius_mm"], C["agar"])
    for k in H["colonies"].values():
        disc(k["x"], k["y"], k["r"], C["colony"])
    return im


def footprint(xn, yn, zn, z=0.0):
    """The camera's field of view on the plane at height z, as four robot-mm corners."""
    k = H["ncam"]
    w, h = k["size"]
    s = k["focal"] / (zn + k["lens"] - z)
    c, sn = np.cos(k["turn"]), np.sin(k["turn"])
    out = []
    for u, v in ((0, 0), (w, 0), (w, h), (0, h)):
        rx, ry = (u - w / 2) / s, -(v - h / 2) / s
        dx, dy = c * rx + sn * ry, -sn * rx + c * ry
        out.append((xn + k["dx"] + dx, yn + k["dy"] + dy))
    return out


# The tour: a high look from the start, a sweep over the deck, then down to the dish for a close look.
dish, t1, wash = H["dish"], H["tubes"]["T1"]["xy"], H["wash"]["xy"]
keys = [(240, 105, 180, "Start: the camera sees only a corner of the deck"),
        (200, 60, 150, "Sweeping the deck from 150 mm up"),
        (110, 60, 150, "Sweeping the deck from 150 mm up"),
        (110, 170, 150, "Tubes and ethanol at the back"),
        (190, 175, 150, "Tubes and ethanol at the back"),
        (dish[0], dish[1] + 22, 120, "Back to the agar plate"),
        (dish[0], dish[1] + 22, 55, "Close up: colonies large enough to pick"),
        (dish[0], dish[1] + 22, 55, "Close up: colonies large enough to pick")]
frames_per_leg = 9
path, captions = [], []
for (a, b) in zip(keys[:-1], keys[1:]):
    for i in range(frames_per_leg):
        f = i / frames_per_leg
        f = f * f * (3 - 2 * f)
        path.append(tuple(a[j] + (b[j] - a[j]) * f for j in range(3)))
        captions.append(b[3] if f > 0.5 else a[3])
path += [keys[-1][:3]] * 8
captions += [keys[-1][3]] * 8

base = deck_map()
frames = []
for (x, y, z), cap in zip(path, captions):
    m = base.copy()
    d = ImageDraw.Draw(m, "RGBA")
    fp = [m2p(*p) for p in footprint(x, y, z, H["surface"])]
    d.polygon(fp, fill=(0, 220, 255, 55), outline=(0, 230, 255, 255), width=3)
    nx, ny = m2p(x, y)
    d.ellipse([nx - 7, ny - 7, nx + 7, ny + 7], outline=C["nozzle"], width=3)
    d.ellipse([nx - 2, ny - 2, nx + 2, ny + 2], fill=C["tip"])
    photo = Image.open(io.BytesIO(S.render_nozzle_photo(H, V, x, y, z))).resize((PW, PH), Image.LANCZOS)
    canvas = Image.new("RGB", (MW + PW + 12, MH + BAR), (11, 37, 69))
    canvas.paste(m, (0, BAR))
    canvas.paste(photo, (MW + 12, BAR))
    dc = ImageDraw.Draw(canvas)
    dc.text((14, 8), "Deck, seen from above", font=F2, fill=(170, 200, 230))
    dc.text((MW + 26, 8), f"Nozzle camera   (nozzle at Z {z:.0f} mm)", font=F2, fill=(170, 200, 230))
    dc.text((14, 27), cap, font=F1, fill=(255, 255, 255))
    frames.append(canvas)

out = ROOT / "demo" / "media" / "sim_nozzle_camera_scan.gif"
pal = frames[len(frames) // 2].quantize(colors=200, method=Image.Quantize.MEDIANCUT)
q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
q[0].save(out, save_all=True, append_images=q[1:], duration=110, loop=0, optimize=False, disposal=1)
frames[len(frames) - 10].save(ROOT / "demo" / "media" / "sim_nozzle_camera_scan_still.png")
print(out, len(frames), "frames", out.stat().st_size // 1024, "KB")
