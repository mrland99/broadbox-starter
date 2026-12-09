"""Side-by-side GIF of the two real-rig runs, time-aligned step by step.

Each run's video is cut into the same six phases (pick on the agar, travel, dip into the tube, travel, rinse in
the ethanol, back up). The phase start times below were read by eye from the videos (IMG_5205 and IMG_5206), so
the alignment is approximate. Every phase is stretched to the same length in both runs, so both runs reach each
step at the same moment. Needs the frames extracted at 10 fps into media/sync/s5205 and s5206 (see the commands
in demo/README.md).

  python demo/make_sync_gif.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC = Path.home() / "broadbox" / "media" / "sync"
OUT = Path(__file__).resolve().parent / "media" / "prototype_runs_synced.gif"
FPS_IN, FPS_OUT, SPEED = 10, 8, 8.0
SCALE_W = 210                                 # output width of each run's video
# phase start times in seconds, then the end of the video
MARKS = {"s5205": [0, 12, 24, 46, 58, 76, 87.5], "s5206": [0, 22, 30, 50, 62, 78, 105.4]}
PHASES = ["Pick a colony from the agar", "Travel to the tube", "Dip into the tube", "Travel to the ethanol",
          "Rinse the pin in ethanol", "Back up to the start"]
CHIPS = ["Pick", "Tube", "Ethanol", "Home"]
CHIP_OF = [0, 1, 1, 2, 2, 3]                 # which chip each phase belongs to
F1 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 19)
F2 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 14)
F3 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)

frames = {k: sorted((SRC / k).glob("f_*.png")) for k in MARKS}
seg_len = [max(MARKS[k][i + 1] - MARKS[k][i] for k in MARKS) / SPEED for i in range(6)]   # output seconds per phase
w0, h0 = Image.open(frames["s5205"][0]).size
W, H = SCALE_W, int(round(h0 * SCALE_W / w0))
GAP, TOP, BOT = 10, 58, 52
canvas_size = (2 * W + 3 * GAP, TOP + H + BOT)
out = []
for i, L in enumerate(seg_len):
    n = max(2, int(round(L * FPS_OUT)))
    for j in range(n):
        f = j / n
        cv = Image.new("RGB", canvas_size, (11, 37, 69))
        d = ImageDraw.Draw(cv)
        d.text((GAP, 6), f"Step: {PHASES[i]}", font=F1, fill=(255, 255, 255))
        d.text((GAP, 32), "Two real runs, aligned step by step (by eye), 8x faster", font=F2,
               fill=(170, 200, 230))
        for col, k in enumerate(MARKS):
            t = MARKS[k][i] + f * (MARKS[k][i + 1] - MARKS[k][i])
            idx = min(len(frames[k]) - 1, int(t * FPS_IN))
            im = Image.open(frames[k][idx]).convert("RGB").resize((W, H), Image.LANCZOS)
            x0 = GAP + col * (W + GAP)
            cv.paste(im, (x0, TOP))
            d.rectangle([x0, TOP, x0 + 64, TOP + 22], fill=(11, 37, 69))
            d.text((x0 + 6, TOP + 3), f"Run {col + 1}", font=F3, fill=(255, 183, 3))
        cw = (canvas_size[0] - GAP * 2) / 4
        for c, name in enumerate(CHIPS):
            x0, y0 = GAP + c * cw, TOP + H + 10
            cur, done = CHIP_OF[i] == c, CHIP_OF[i] > c
            fill = (255, 183, 3) if cur else ((0, 180, 216) if done else (32, 58, 92))
            d.rounded_rectangle([x0, y0, x0 + cw - 8, y0 + BOT - 18], 8, fill=fill)
            d.text((x0 + 10, y0 + 8), f"{c + 1}  {name}", font=F3, fill=(11, 37, 69) if (cur or done) else (150, 175, 205))
        out.append(cv)
pal = out[len(out) // 3].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in out]
q[0].save(OUT, save_all=True, append_images=q[1:], duration=int(1000 / FPS_OUT), loop=0, optimize=False, disposal=1)
out[int(len(out) * 0.4)].save(OUT.with_name("prototype_runs_synced_still.jpg"), quality=88)
print(OUT, len(out), "frames", OUT.stat().st_size // 1024, "KB", canvas_size)
