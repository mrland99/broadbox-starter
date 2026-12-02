"""Calibration helpers for real nozzle-camera photos.

The simulation's flat colours do not hold on real photos (lighting, glare on the PEI sheet, white balance), so these
helpers use shapes and strong colour only:

  find_grid_lines(image)   straight lines by edge detection (Canny) and a probabilistic Hough transform, grouped
                           into two near-perpendicular families and merged, plus their crossings in pixels. This
                           needs visible lines on the sheet. A smooth PEI sheet has no printed grid: draw or tape
                           thin lines at known X and Y (for example X = 50, 100, 150 and Y = 55, 105, 155).
  find_red_marker(image)   the centroid of the largest strongly red blob. A steel pin tip is grey and hard to find
                           in a photo; a dab of bright red paint or nail polish on the pin tip makes it easy.
                           Because the camera and the pin both ride on the carriage, the pin tip appears at the same
                           pixel in every photo (as long as the pin hangs straight), so this is measured once.
  estimate_scale(a, b, dx, dy)
                           mm per pixel and the camera's turn, from two photos of the same flat area taken with
                           the nozzle moved by a known (dx, dy) mm at the same Z, using phase correlation. The
                           scale holds for the height of what was photographed (the sheet, or the agar surface if
                           the photos are of the agar); things higher up look bigger.

Command line (run from the nozzle-cam folder):
    python hardware/calibrate.py lines  photo.png [--out annotated.png]
    python hardware/calibrate.py marker photo.png
    python hardware/calibrate.py scale  photo_a.png photo_b.png --dx 10 --dy 0
"""

from __future__ import annotations

import argparse
import json
import math
import sys

import numpy as np


def _load(image):
    import cv2
    if isinstance(image, (str, bytes)) and not isinstance(image, bytes):
        bgr = cv2.imread(image, cv2.IMREAD_COLOR)
        if bgr is None:
            raise FileNotFoundError(image)
        return bgr
    if isinstance(image, bytes):
        arr = np.frombuffer(image, np.uint8)
        return cv2.imdecode(arr, cv2.IMREAD_COLOR)
    arr = np.asarray(image)
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)       # numpy arrays are taken as RGB


def find_grid_lines(image, min_length_frac: float = 0.25, merge_px: float = 12.0) -> dict:
    """Return {"families": [[line, ...], [line, ...]], "crossings": [[u, v], ...]}; each line is
    {"theta_deg", "rho", "votes"} in Hesse normal form (u*cos(theta) + v*sin(theta) = rho)."""
    import cv2
    bgr = _load(image)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    gray = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(gray, 40, 120)
    h, w = gray.shape
    min_len = int(min_length_frac * min(h, w))
    segs = cv2.HoughLinesP(edges, 1, np.pi / 360, threshold=60, minLineLength=min_len, maxLineGap=20)
    if segs is None:
        return {"families": [[], []], "crossings": [], "image_px": [w, h]}
    lines = []
    for x1, y1, x2, y2 in np.asarray(segs).reshape(-1, 4).astype(float):
        theta = math.atan2(x2 - x1, -(y2 - y1))          # normal direction of the segment
        if theta < 0:
            theta += math.pi
        if theta >= math.pi:
            theta -= math.pi
        rho = x1 * math.cos(theta) + y1 * math.sin(theta)
        lines.append((theta, rho, math.hypot(x2 - x1, y2 - y1)))
    # Dominant direction: length-weighted histogram of theta folded to [0, 90) degrees.
    folded = np.array([math.degrees(t) % 90 for t, _, _ in lines])
    weights = np.array([L for _, _, L in lines])
    hist, edges_deg = np.histogram(folded, bins=90, range=(0, 90), weights=weights)
    peak = float(edges_deg[int(np.argmax(hist))] + 0.5)
    fams = [[], []]
    for t, r, L in lines:
        d = math.degrees(t)
        for k, centre in enumerate((peak, peak + 90)):
            diff = (d - centre + 90) % 180 - 90
            if abs(diff) < 8:
                fams[k].append((t, r, L))
    merged = []
    for fam in fams:
        # Put rho on a common orientation, sort, and merge lines closer than merge_px (both edges of one line).
        out = []
        for t, r, L in sorted(fam, key=lambda a: a[1]):
            if out and abs(r - out[-1]["rho_sum"] / out[-1]["w"]) < merge_px and abs(t - out[-1]["t"]) < 0.15:
                g = out[-1]
                g["rho_sum"] += r * L
                g["w"] += L
            else:
                out.append({"t": t, "rho_sum": r * L, "w": L})
        merged.append([{"theta_deg": round(math.degrees(g["t"]), 2), "rho": round(g["rho_sum"] / g["w"], 1),
                        "votes": round(g["w"], 1)} for g in out])
    crossings = []
    for a in merged[0]:
        for b in merged[1]:
            ta, tb = math.radians(a["theta_deg"]), math.radians(b["theta_deg"])
            m = np.array([[math.cos(ta), math.sin(ta)], [math.cos(tb), math.sin(tb)]])
            if abs(np.linalg.det(m)) < 1e-6:
                continue
            u, v = np.linalg.solve(m, [a["rho"], b["rho"]])
            if 0 <= u < w and 0 <= v < h:
                crossings.append([round(float(u), 1), round(float(v), 1)])
    return {"families": merged, "crossings": crossings, "image_px": [w, h]}


def find_red_marker(image, min_area_px: int = 20) -> dict | None:
    """The largest strongly red blob: {"u", "v", "area_px"} or None. Tune the thresholds on a real photo."""
    import cv2
    bgr = _load(image)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    lo = cv2.inRange(hsv, (0, 120, 70), (10, 255, 255))
    hi = cv2.inRange(hsv, (170, 120, 70), (180, 255, 255))
    mask = cv2.morphologyEx(lo | hi, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask)
    if n <= 1:
        return None
    k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    if stats[k, cv2.CC_STAT_AREA] < min_area_px:
        return None
    return {"u": round(float(cents[k][0]), 1), "v": round(float(cents[k][1]), 1),
            "area_px": int(stats[k, cv2.CC_STAT_AREA])}


def estimate_scale(image_a, image_b, dx_mm: float, dy_mm: float) -> dict:
    """Two photos at the same Z, the nozzle moved by (dx_mm, dy_mm) between them. The scene shifts the opposite
    way in the image. Returns px_per_mm, mm_per_px, the shift in pixels and the camera turn in degrees (the angle
    between the image's shift direction and the expected one for an unturned camera with +X to the right and +Y
    up in the image)."""
    import cv2
    a = cv2.cvtColor(_load(image_a), cv2.COLOR_BGR2GRAY).astype(np.float32)
    b = cv2.cvtColor(_load(image_b), cv2.COLOR_BGR2GRAY).astype(np.float32)
    win = cv2.createHanningWindow(a.shape[::-1], cv2.CV_32F)
    (su, sv), response = cv2.phaseCorrelate(a, b, win)
    shift_px = math.hypot(su, sv)
    move_mm = math.hypot(dx_mm, dy_mm)
    if move_mm <= 0:
        raise ValueError("dx and dy are both zero")
    # Moving the camera +X moves the scene -u; moving +Y moves the scene +v (image v grows downwards).
    expected = math.atan2(dy_mm, -dx_mm)
    seen = math.atan2(sv, su)
    turn = math.degrees((seen - expected + math.pi) % (2 * math.pi) - math.pi)
    return {"shift_px": [round(su, 2), round(sv, 2)], "px_per_mm": round(shift_px / move_mm, 4),
            "mm_per_px": round(move_mm / shift_px, 5) if shift_px > 0 else None,
            "turn_deg": round(turn, 2), "confidence": round(float(response), 3)}


def annotate(image, found: dict, marker: dict | None, out_path: str) -> None:
    import cv2
    bgr = _load(image).copy()
    h, w = bgr.shape[:2]
    for fam, colour in zip(found["families"], ((255, 200, 0), (0, 200, 255))):
        for ln in fam:
            t, r = math.radians(ln["theta_deg"]), ln["rho"]
            c, s = math.cos(t), math.sin(t)
            p0 = np.array([c * r, s * r])
            d = np.array([-s, c]) * (w + h)
            cv2.line(bgr, tuple(int(v) for v in p0 - d), tuple(int(v) for v in p0 + d), colour, 2)
    for u, v in found["crossings"]:
        cv2.circle(bgr, (int(u), int(v)), 8, (255, 0, 255), 2)
    if marker:
        cv2.drawMarker(bgr, (int(marker["u"]), int(marker["v"])), (0, 0, 255), cv2.MARKER_CROSS, 30, 3)
    cv2.imwrite(out_path, bgr)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Calibrate the nozzle camera from photos.")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("lines")
    a.add_argument("photo")
    a.add_argument("--out", help="write an annotated copy here")
    b = sub.add_parser("marker")
    b.add_argument("photo")
    c = sub.add_parser("scale")
    c.add_argument("photo_a")
    c.add_argument("photo_b")
    c.add_argument("--dx", type=float, required=True, help="nozzle X of photo b minus photo a, mm")
    c.add_argument("--dy", type=float, required=True, help="nozzle Y of photo b minus photo a, mm")
    args = p.parse_args(argv)
    if args.cmd == "lines":
        found = find_grid_lines(args.photo)
        marker = find_red_marker(args.photo)
        print(json.dumps({**found, "red_marker": marker}, indent=1))
        if args.out:
            annotate(args.photo, found, marker, args.out)
    elif args.cmd == "marker":
        print(json.dumps(find_red_marker(args.photo)))
    else:
        print(json.dumps(estimate_scale(args.photo_a, args.photo_b, args.dx, args.dy), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
