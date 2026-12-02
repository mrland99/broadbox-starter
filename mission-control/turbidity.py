"""Morning-after growth check: did the broth in a culture tube turn cloudy overnight?

The idea in plain words. Each tube is photographed held in front of a white printed page. Clear broth is a
transparent amber filter: light passes through it to the page and back, so the broth looks deep amber and the print
behind it shows through. Once bacteria have grown, the cells scatter light back before it reaches the page, so the
broth looks paler and milky, and the print behind it fades.

We measure two things inside the middle of the broth column, away from the glass edges:

1. Colour depth (the main score). The photo's colours are first corrected with the bare page beside the tube as
   the white reference, so a warm or a cold lamp gives the same numbers. Then we take the typical (median)
   saturation of the broth: about 0.9 for clear amber broth, lower for milky broth. Markings printed on the tube
   cover only a few pixels, so the median ignores them.
2. Print see-through (supporting evidence). Fine detail (letter edges) inside the broth divided by fine detail on
   the bare page beside it. The graduations printed on the tube stay sharp whatever the broth does and move when
   the tube is turned, so this number is noisier; it is shown, but the call rests on colour depth.

    change = colour depth after / colour depth before
    growth = "yes" below 0.75, "unclear" from 0.75 to 0.90, "no" above 0.90

The thresholds are a first guess. No after-incubation photo exists yet (2026-12-02); the before photos of each tube
agree with each other to about 1 %, and a simulated milky tube (simulate_cloudy, for testing only) falls far below
0.75. Real cloudy tubes must confirm the thresholds.

Only numpy and pillow are used.
"""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

WORK_HEIGHT = 1000            # photos are shrunk to this height before measuring
GROWTH_BELOW, CLEAR_ABOVE = 0.75, 0.90


def load(source) -> Image.Image:
    """A photo from a path or bytes, turned upright (phone EXIF) and shrunk to WORK_HEIGHT pixels tall."""
    im = Image.open(io.BytesIO(source) if isinstance(source, (bytes, bytearray)) else source)
    im = ImageOps.exif_transpose(im).convert("RGB")
    if im.height > WORK_HEIGHT:
        im = im.resize((round(im.width * WORK_HEIGHT / im.height), WORK_HEIGHT), Image.LANCZOS)
    return im


def _hsv(rgb: np.ndarray):
    a = rgb.astype(np.float32) / 255.0
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return hue, sat, mx


def _run(mask_1d: np.ndarray, centre: int):
    """The contiguous run of True values that contains `centre`."""
    lo = hi = centre
    while lo > 0 and mask_1d[lo - 1]:
        lo -= 1
    while hi < len(mask_1d) - 1 and mask_1d[hi + 1]:
        hi += 1
    return lo, hi


def find_tube(im: Image.Image, margin: float = 0.3):
    """The box (x0, y0, x1, y1) of the broth column: the largest upright patch of yellow-to-amber pixels that are
    clearly more saturated than the rest of the photo. Returns None when no such patch is found."""
    rgb = np.asarray(im)
    hue, sat, val = _hsv(rgb)
    # The page can itself look warm (saturation about 0.4 under lab light), so the cut sits above the photo's
    # typical saturation.
    cut = float(np.clip(np.median(sat) + margin, 0.3, 0.8))
    mask = (hue > 15) & (hue < 65) & (sat > cut) & (val > 0.25)
    if mask.sum() < 500:
        return None
    cols = mask.mean(axis=0)
    c = int(np.argmax(np.convolve(cols, np.ones(9) / 9, mode="same")))
    x0, x1 = _run(cols > 0.35 * cols[c], c)
    if x1 - x0 < 10:
        return None
    rows = mask[:, x0:x1 + 1].mean(axis=1)
    r = int(np.argmax(np.convolve(rows, np.ones(15) / 15, mode="same")))
    y0, y1 = _run(rows > 0.5, r)
    if y1 - y0 < 1.5 * (x1 - x0):
        return None
    return int(x0), int(y0), int(x1), int(y1)


def _detail(gray: np.ndarray) -> float:
    """Fine detail: the mean absolute difference between the image and a blurred copy, over the mean brightness."""
    if gray.size < 100:
        return float("nan")
    blur = np.asarray(Image.fromarray(gray.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), np.float32)
    return float(np.mean(np.abs(gray - blur)) / max(float(gray.mean()), 1.0))


def measure(source, box=None, fallback_box=None) -> dict:
    """Colour depth and print see-through of one tube photo.

    `box` (x0, y0, x1, y1) is the tube, in pixels of the shrunk photo or as fractions 0..1 of its width and height;
    found automatically when not given. `fallback_box` (fractions) is used when the automatic search fails, for
    example the tube's place in the before photo."""
    im = load(source)
    W, H = im.size
    how = "drawn by hand"
    if box is not None and max(box) <= 1.0:
        box = (box[0] * W, box[1] * H, box[2] * W, box[3] * H)
    if box is None:
        how = "found automatically"
        box = find_tube(im) or find_tube(im, margin=0.15)
    if box is None and fallback_box is not None:
        how = "taken from the before photo"
        box = (fallback_box[0] * W, fallback_box[1] * H, fallback_box[2] * W, fallback_box[3] * H)
    if box is None:
        return {"ok": False, "reason": "No tube was found automatically; draw a box around the tube.", "size": [W, H]}
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    w, h = max(x1 - x0, 4), max(y1 - y0, 4)
    # The middle of the broth: away from the glass edges, the meniscus and the rounded bottom.
    core = (x0 + int(0.18 * w), y0 + int(0.10 * h), x1 - int(0.18 * w), y0 + int(0.85 * h))
    gap, side = max(4, int(0.35 * w)), max(8, w)
    refs = [(x0 - gap - side, core[1], x0 - gap, core[3]), (x1 + gap, core[1], x1 + gap + side, core[3])]
    refs = [r for r in refs if r[0] >= 0 and r[2] <= W]
    if not refs:
        return {"ok": False, "reason": "No bare page beside the tube to use as the white reference.", "size": [W, H]}
    rgb = np.asarray(im, np.float32)
    page_px = np.concatenate([rgb[r[1]:r[3], r[0]:r[2]].reshape(-1, 3) for r in refs])
    page = np.median(page_px, axis=0)
    broth = np.clip(rgb[core[1]:core[3], core[0]:core[2]] / np.maximum(page, 1.0) * 230.0, 0, 255)
    _, sat, val = _hsv(broth)
    gray = np.asarray(im.convert("L"), np.float32)
    inside = _detail(gray[core[1]:core[3], core[0]:core[2]])
    page_detail = float(np.nanmean([_detail(gray[r[1]:r[3], r[0]:r[2]]) for r in refs]))
    return {"ok": True, "size": [W, H], "box_how": how, "tube_box": [x0, y0, x1, y1], "core_box": list(core),
            "tube_box_frac": [x0 / W, y0 / H, x1 / W, y1 / H], "page_boxes": [list(r) for r in refs],
            "page_rgb": [round(float(v)) for v in page],
            "colour_depth": round(float(np.median(sat)), 3),
            "lightness": round(float(np.median(val)), 3),
            "see_through": round(inside / page_detail, 3) if page_detail > 0 else None}


def verdict(before: dict, after: dict) -> dict:
    """Compare one tube before and after incubation."""
    if not (before.get("ok") and after.get("ok")) or not before.get("colour_depth"):
        return {"call": "unknown", "change": None,
                "sentence": "The check could not run: the tube was not found in one of the photos. Draw a box."}
    change = after["colour_depth"] / before["colour_depth"]
    print_change = (after["see_through"] / before["see_through"]) if before.get("see_through") else None
    if change < GROWTH_BELOW:
        call, words = "yes", "The broth has turned pale and milky: the colony grew."
    elif change < CLEAR_ABOVE:
        call, words = "unclear", "The broth is somewhat paler. Look at the tube by eye before deciding."
    else:
        call, words = "no", "The broth is as clear and amber as before: no growth seen."
    detail = (f" Colour depth {before['colour_depth']:.2f} before and {after['colour_depth']:.2f} after "
              f"({change * 100:.0f} % kept).")
    if print_change is not None:
        detail += f" Print behind the tube: {print_change * 100:.0f} % of its detail kept."
    return {"call": call, "change": round(change, 3),
            "print_change": round(print_change, 3) if print_change is not None else None,
            "sentence": words + detail}


def annotate(source, m: dict) -> bytes:
    """A JPEG of the shrunk photo with the tube (white), the part measured (amber) and the page reference strips
    (cyan) outlined."""
    im = load(source)
    d = ImageDraw.Draw(im)
    if m.get("ok"):
        d.rectangle(m["tube_box"], outline=(255, 255, 255), width=2)
        d.rectangle(m["core_box"], outline=(255, 170, 0), width=4)
        for r in m["page_boxes"]:
            d.rectangle(r, outline=(0, 220, 255), width=4)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82)
    return buf.getvalue()


def simulate_cloudy(source, m: dict, strength: float = 0.7) -> bytes:
    """A made-up 'after' photo, for testing only: the tube is blurred and washed toward a pale milky yellow, the way
    turbid broth looks. A positive control, because no real after-incubation photo exists yet."""
    im = load(source)
    x0, y0, x1, y1 = m["tube_box"]
    crop = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(6))
    page = tuple(int(v) for v in m.get("page_rgb", (225, 215, 190)))
    milky = tuple(min(255, int(p * 1.02) + d) for p, d in zip(page, (8, 4, -12)))
    im.paste(Image.blend(crop, Image.new("RGB", crop.size, milky), strength), (x0, y0))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return buf.getvalue()


def check_pair(before_src, after_src, box_before=None, box_after=None) -> dict:
    b = measure(before_src, box_before)
    a = measure(after_src, box_after, fallback_box=b.get("tube_box_frac"))
    return {"before": b, "after": a, **verdict(b, a)}


if __name__ == "__main__":
    import argparse
    import json
    p = argparse.ArgumentParser(description="Did a tube turn cloudy? Compares a before and an after photo.")
    p.add_argument("before")
    p.add_argument("after")
    args = p.parse_args()
    out = check_pair(Path(args.before), Path(args.after))
    print(out["sentence"])
    print(json.dumps({k: out[k] for k in ("call", "change", "print_change")}))
