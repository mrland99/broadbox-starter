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
# Square the camera to the grid for the slides; in the sandbox its turn is hidden and a few degrees off.
H["ncam"]["turn"] = float(np.radians(90.0))
C = S.COLOURS
K = 2.0                                     # map pixels per mm
MW, MH = int(250 * K), int(210 * K)
PW, PH = int(MH * 4 / 3), MH                # photo panel keeps the 4:3 camera shape
BAR = 54
TRACK = 54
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


# Part 1, exploring: a high look from the start, a sweep over the deck, then down to the dish for a close look.
# Part 2, the protocol in its real order, flown along the hidden true-answer moves: pick a colony, dip it into T1,
# rinse in ethanol, pick another colony, dip it into T2, rinse again, return to the start.
dish = H["dish"]
STEPS = ["Pick colony", "Into tube T1", "Rinse pin", "Pick another", "Into tube T2", "Rinse again", "Back to start"]
keys = [(240, 105, 180), (200, 60, 150), (110, 60, 150), (110, 170, 150), (190, 175, 150),
        (dish[0], dish[1] + 22, 120), (dish[0], dish[1] + 22, 55)]
explore_caps = ["Exploring: the camera sees only a corner of the deck", "Exploring: sweeping the deck from 150 mm up",
                "Exploring: sweeping the deck from 150 mm up", "Exploring: tubes and ethanol at the back",
                "Exploring: tubes and ethanol at the back", "Exploring: back over the agar plate",
                "Exploring: close up, colonies large enough to pick"]
path, captions, stepnow = [], [], []
for i, (a, b) in enumerate(zip(keys[:-1], keys[1:])):
    for k in range(7):
        f = k / 7
        f = f * f * (3 - 2 * f)
        path.append(tuple(a[j] + (b[j] - a[j]) * f for j in range(3)))
        captions.append(explore_caps[i + 1] if f > 0.5 else explore_caps[i])
        stepnow.append(-1)
path += [keys[-1]] * 5
captions += [explore_caps[-1]] * 5
stepnow += [-1] * 5

ref = [(m["x"], m["y"], m["z"]) for m in H["reference"]["moves"]]
moves = [ref[0]]
for m in ref[1:]:
    if np.linalg.norm(np.subtract(m, moves[-1])) > 1e-6:
        moves.append(m)                                   # drop the repeated fill-in positions
names = list(H["colonies"])
def colony_at(x, y):
    return min(names, key=lambda n: np.hypot(H["colonies"][n]["x"] - x, H["colonies"][n]["y"] - y))
pick1, pick2 = colony_at(*moves[1][:2]), colony_at(*moves[10][:2])
label = {0: f"Pick colony {pick1}", 1: "Dip it into tube T1", 2: "Rinse the pin in ethanol",
         3: f"Pick a different colony, {pick2}", 4: "Dip it into tube T2", 5: "Rinse the pin again",
         6: "Back to the start position"}
prev = path[-1]
for k, m in enumerate(moves):
    step = min(k // 3, 6)                                 # three moves (over, down, up) per stop; the last is home
    n = max(2, min(14, int(np.linalg.norm(np.subtract(m, prev)) / 22)))
    for i in range(1, n + 1):
        f = i / n
        path.append(tuple(prev[j] + (m[j] - prev[j]) * f for j in range(3)))
        captions.append(f"Protocol step {step + 1} of 7: {label[step]}")
        stepnow.append(step)
    if k % 3 == 1 or k == len(moves) - 1:                 # hold at the bottom of each dip
        path += [m] * 4
        captions += [captions[-1]] * 4
        stepnow += [step] * 4
    prev = m
path += [moves[-1]] * 8
captions += ["All seven steps done, no crash"] * 8
stepnow += [7] * 8

base = deck_map()
frames = []
for (x, y, z), cap, sn in zip(path, captions, stepnow):
    m = base.copy()
    d = ImageDraw.Draw(m, "RGBA")
    fp = [m2p(*p) for p in footprint(x, y, z, H["surface"])]
    d.polygon(fp, fill=(0, 220, 255, 55), outline=(0, 230, 255, 255), width=3)
    nx, ny = m2p(x, y)
    d.ellipse([nx - 7, ny - 7, nx + 7, ny + 7], outline=C["nozzle"], width=3)
    d.ellipse([nx - 2, ny - 2, nx + 2, ny + 2], fill=C["tip"])
    photo = Image.open(io.BytesIO(S.render_nozzle_photo(H, V, x, y, z))).resize((PW, PH), Image.LANCZOS)
    canvas = Image.new("RGB", (MW + PW + 12, MH + BAR + TRACK), (11, 37, 69))
    canvas.paste(m, (0, BAR))
    canvas.paste(photo, (MW + 12, BAR))
    dc = ImageDraw.Draw(canvas)
    dc.text((14, 8), "Deck, seen from above", font=F2, fill=(170, 200, 230))
    dc.text((MW + 26, 8), f"Nozzle camera   (nozzle at Z {z:.0f} mm)", font=F2, fill=(170, 200, 230))
    dc.text((14, 27), cap, font=F1, fill=(255, 255, 255))
    tw = (MW + PW + 12 - 28) / 7
    for i, nm in enumerate(STEPS):
        x0, y0 = 14 + i * tw, MH + BAR + 10
        done, cur = sn > i, sn == i
        fill = (0, 180, 216) if done else ((255, 183, 3) if cur else (32, 58, 92))
        dc.rounded_rectangle([x0, y0, x0 + tw - 8, y0 + TRACK - 20], 8, fill=fill)
        dc.text((x0 + 10, y0 + 7), f"{i + 1}  {nm}", font=F2, fill=(11, 37, 69) if (done or cur) else (150, 175, 205))
    frames.append(canvas)

out = ROOT / "demo" / "media" / "sim_nozzle_camera_scan.gif"
pal = frames[len(frames) // 2].quantize(colors=200, method=Image.Quantize.MEDIANCUT)
q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
q[0].save(out, save_all=True, append_images=q[1:], duration=110, loop=0, optimize=False, disposal=1)
frames[-30].save(ROOT / "demo" / "media" / "sim_nozzle_camera_scan_still.png")
print(out, len(frames), "frames", out.stat().st_size // 1024, "KB")
