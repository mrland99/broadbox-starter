"""Render a run into an animated GIF for the presentation: the protocol steps, the deck map with the camera photos
placed where they were taken, the newest photo and a plain sentence of what just happened. Pillow only."""

from __future__ import annotations

import math
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from protocol import crash_sentence
from runstate import snapshot

HERE = Path(__file__).resolve().parent
W, H = 1280, 720
BG, PANEL, SHEET = (24, 32, 26), (34, 43, 36), (62, 72, 62)
INK, MUTED, GRID = (239, 232, 208), (142, 154, 140), (120, 132, 118)
DONE, ACTIVE, CRASH, PENDING = (120, 220, 210), (255, 154, 31), (255, 75, 75), (58, 69, 59)
EVENT_COLOURS = {"pick": (230, 110, 80), "dip": (90, 150, 255), "wash": (120, 220, 210), "agar": (245, 225, 150)}
MAP_X0, MAP_Y0, MAP_S = 28, 212, 2.25          # deck map origin (pixels) and pixels per mm
PHOTO_BOX = (676, 212, 1252, 596)
KEEP = 0.7                                     # the middle share of each photo drawn on the map


@lru_cache(maxsize=16)
def font(size: int, bold: bool = False):
    for path, index in (("/System/Library/Fonts/Avenir Next Condensed.ttc", 2 if bold else 0),
                        ("/System/Library/Fonts/Avenir Next.ttc", 2 if bold else 0),
                        ("/System/Library/Fonts/Helvetica.ttc", 1 if bold else 0)):
        try:
            return ImageFont.truetype(path, size, index=index)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def to_map(x, y):
    return MAP_X0 + x * MAP_S, MAP_Y0 + (210 - y) * MAP_S


@lru_cache(maxsize=256)
def _photo_tile(path: str, w_px: int, h_px: int, turn_deg: float):
    # Only the middle of each photo: the edges are where an unknown mount angle misplaces things most.
    im = Image.open(path).convert("RGBA")
    cw, ch = im.width * KEEP, im.height * KEEP
    im = im.crop((int((im.width - cw) / 2), int((im.height - ch) / 2), int((im.width + cw) / 2),
                  int((im.height + ch) / 2))).resize((max(2, int(w_px * KEEP)), max(2, int(h_px * KEEP))),
                                                     Image.BILINEAR)
    return im.rotate(-turn_deg, expand=True, resample=Image.BILINEAR)


def draw_map(img: Image.Image, snap: dict):
    cam = snap["camera"]
    layer = Image.new("RGBA", (int(250 * MAP_S), int(210 * MAP_S)), SHEET + (255,))
    # Highest photos first, so the closer, sharper ones lie on top. The photo taken where each experiment ended
    # (usually the start position) is left out of the map; it still shows as the newest photo.
    photos = [p for e in snap["experiments"] for p in e["photos"] if p.get("nozzle") and p.get("footprint")]
    for p in sorted(photos, key=lambda p: -p["nozzle"][2]):
        if True:
            fw, fh = p["footprint"]
            tile = _photo_tile(p["file"], int(fw * MAP_S), int(fh * MAP_S), cam["turn_deg"])
            cx = (p["nozzle"][0] + cam["dx"]) * MAP_S
            cy = (210 - (p["nozzle"][1] + cam["dy"])) * MAP_S
            layer.paste(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)), tile)
    img.paste(layer.convert("RGB"), (MAP_X0, MAP_Y0))
    d = ImageDraw.Draw(img)
    x0, y0 = to_map(0, 210)
    x1, y1 = to_map(250, 0)
    d.rectangle([x0, y0, x1, y1], outline=GRID, width=2)
    for gx in range(0, 251, 50):
        a, b = to_map(gx, 5), to_map(gx, 205)
        d.line([a, b], fill=GRID + (90,), width=1)
    for gy in range(5, 206, 50):
        a, b = to_map(0, gy), to_map(250, gy)
        d.line([a, b], fill=GRID, width=1)
    sx, sy = to_map(*snap["start"][:2])
    d.rectangle([sx - 7, sy - 7, sx + 7, sy + 7], outline=INK, width=2)
    exps = snap["experiments"]
    for i, e in enumerate(exps):
        pts = [to_map(p[0], p[1]) for p in e["path"]]
        last = i == len(exps) - 1
        if len(pts) > 1:
            d.line(pts, fill=ACTIVE if last else (110, 98, 70), width=4 if last else 2, joint="curve")
        if last:
            for ev in e["events"]:
                k = ev["move"]
                if k is not None and k < len(e["path"]) and ev["kind"] in EVENT_COLOURS:
                    x, y = to_map(*e["path"][k][:2])
                    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=EVENT_COLOURS[ev["kind"]], outline=BG, width=2)
            if pts:
                x, y = pts[-1]
                if e["crashed_in_move"] is not None:
                    d.line([x - 11, y - 11, x + 11, y + 11], fill=CRASH, width=5)
                    d.line([x - 11, y + 11, x + 11, y - 11], fill=CRASH, width=5)
                else:
                    d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=ACTIVE, width=4)
    d.text((MAP_X0, MAP_Y0 + 210 * MAP_S + 6), "The deck as the camera saw it: each photo placed roughly where it was taken",
           font=font(17), fill=MUTED)


def draw_steps(d: ImageDraw.ImageDraw, snap: dict):
    n = len(snap["steps"])
    left, right, y = 100, W - 100, 122
    gap = (right - left) / (n - 1)
    d.line([left, y, right, y], fill=PENDING, width=6)
    for i, s in enumerate(snap["steps"]):
        x = left + i * gap
        if i and snap["steps"][i]["state"] == "done":
            d.line([x - gap, y, x, y], fill=DONE, width=6)
        colour = {"done": DONE, "active": ACTIVE, "crash": CRASH}.get(s["state"], PENDING)
        r = 22
        d.ellipse([x - r, y - r, x + r, y + r], fill=colour if s["state"] != "pending" else BG, outline=colour,
                  width=4)
        d.text((x, y), str(i + 1), font=font(24, True), fill=BG if s["state"] != "pending" else MUTED, anchor="mm")
        d.text((x, y + 32), s["label"], font=font(20, s["state"] != "pending"), fill=INK if s["state"] != "pending"
               else MUTED, anchor="ma")
        if s.get("what") and s["id"].startswith("pick"):
            d.text((x, y + 56), s["what"], font=font(18, True), fill=DONE, anchor="ma")


def message_for(snap: dict) -> str:
    cur = snap["experiments"][-1] if snap["experiments"] else None
    if not cur:
        return "Waiting for the first experiment."
    if cur["crashed_in_move"] is not None:
        class E:  # the few fields crash_sentence reads
            pass
        e = E()
        e.number, e.crashed_in_move, e.events, e.final = cur["n"], cur["crashed_in_move"], cur["events"], \
            cur["final"] or (cur["path"][-1] if cur["path"] else None)
        return crash_sentence(e)
    if cur["steps"]:
        return cur["steps"][-1]["sentence"]
    return cur["rationale"] or f"Experiment {cur['n']}."


def frame(snap: dict) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((28, 22), "Colony Picker Mission Control", font=font(34, True), fill=INK)
    t = snap["totals"]
    cur = snap["current"]
    d.text((W - 28, 22), f"Experiment {cur or 0} of {t['budget']}   {t['distance_mm']:.0f} mm travelled   "
           f"{t['photos']} photos", font=font(24), fill=MUTED, anchor="ra")
    draw_steps(d, snap)
    draw_map(img, snap)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = PHOTO_BOX
    d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=PANEL)
    lp = snap["latest_photo"]
    if lp:
        ph = Image.open(lp["file"]).convert("RGB")
        ph.thumbnail((x1 - x0, y1 - y0))
        img.paste(ph, (x0 + (x1 - x0 - ph.width) // 2, y0 + (y1 - y0 - ph.height) // 2))
        nz = lp.get("nozzle") or [0, 0, 0]
        d.text((x0, y1 + 8), f"Nozzle camera, experiment {lp['experiment']}, move {lp['move']}, nozzle at "
               f"{nz[0]:.0f}, {nz[1]:.0f}, {nz[2]:.0f} mm", font=font(18), fill=MUTED)
    else:
        d.text(((x0 + x1) / 2, (y0 + y1) / 2), "No photo yet", font=font(26), fill=MUTED, anchor="mm")
    msg = message_for(snap)
    colour = CRASH if msg.startswith("Crash in") else (DONE if snap["complete_in"] else INK)
    _wrap(d, msg, (x0, y1 + 36), x1 - x0, font(26, True), colour)
    return img


def _wrap(d, text, xy, width, f, fill):
    words, line, y = text.split(), "", xy[1]
    for w in words:
        trial = (line + " " + w).strip()
        if d.textlength(trial, font=f) > width and line:
            d.text((xy[0], y), line, font=f, fill=fill)
            y += f.size + 6
            line = w
        else:
            line = trial
    if line:
        d.text((xy[0], y), line, font=f, fill=fill)


def export(exps, budget, start, cam, out_dir: Path = HERE / "exports", scale: float = 1.0, move_ms: int = 260,
           max_frames: int = 160) -> Path:
    """Write the whole run as an animated GIF; returns its path."""
    frames, durations = [], []
    plan = []
    for i, e in enumerate(exps):
        for r in range(0, e.executed + 1):
            plan.append((i, r, move_ms if r < e.executed else 1400))
    if len(plan) > max_frames:                     # keep every experiment's last frame, thin the moves
        keep = max(1, math.ceil(len(plan) / max_frames))
        plan = [p for k, p in enumerate(plan) if k % keep == 0 or p[2] > move_ms]
    for i, r, ms in plan:
        im = frame(snapshot(exps, i, r, budget, start, cam))
        if scale != 1.0:
            im = im.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
        frames.append(im.quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
        durations.append(ms)
    if durations:
        durations[-1] = 4000
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"colony_picker_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.gif"
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=False,
                   disposal=1)
    return path
