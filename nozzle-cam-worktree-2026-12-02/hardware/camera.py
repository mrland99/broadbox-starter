"""The nozzle camera: an Arducam 1080p autofocus USB (UVC) camera clamped beside the nozzle, looking down.

UVCCamera keeps the camera open between photos (opening a UVC camera takes one to two seconds and restarts its
autofocus). For each photo it:
  1. throws away a few buffered frames, because the camera keeps frames from before the move in its buffer;
  2. lets autofocus settle: it reads frames until the image sharpness (variance of the Laplacian) stops changing,
     or a time limit passes;
  3. converts the last frame to RGB, resizes it (keeping the 16:9 shape by default, 1920x1080 to 960x540) and
     returns PNG bytes.
Fixed focus: on Linux (V4L2) OpenCV can switch autofocus off and set a focus value; on macOS (AVFoundation) these
settings are usually ignored by the driver. Whether each setting was accepted is recorded in the photo's metadata.

FakeCamera draws a synthetic downward view (green sheet, light grid lines, a red pin tip) for tests and dry runs.
No real camera is opened unless UVCCamera.open() is called.

Command line (run from the nozzle-cam folder):
    python hardware/camera.py --list                 # names of attached cameras (macOS: does not open them)
    python hardware/camera.py --list --probe         # opens indexes 0..5 briefly to show which ones work
    python hardware/camera.py --index 1 --snap hardware/runs/snap.png
    python hardware/camera.py --fake --snap hardware/runs/fake.png
"""

from __future__ import annotations

import argparse
import io
import math
import platform
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
from PIL import Image, ImageDraw


@dataclass
class Photo:
    png: bytes                       # resized PNG, what the agent sees
    full_png: Optional[bytes] = None  # full resolution PNG, if asked for
    size: tuple = (0, 0)
    meta: dict = field(default_factory=dict)


def to_png(rgb: np.ndarray, size: Optional[tuple]) -> tuple:
    """RGB uint8 array -> (PNG bytes, (w, h)). size=None keeps the original size."""
    im = Image.fromarray(np.ascontiguousarray(rgb))
    if size is not None and tuple(size) != im.size:
        im = im.resize(tuple(int(v) for v in size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue(), im.size


def sharpness(gray: np.ndarray) -> float:
    """Variance of a 3x3 Laplacian: higher is sharper. Pure numpy so it also works without OpenCV."""
    g = gray.astype(np.float32)
    lap = (-4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:])
    return float(lap.var())


# ----------------------------------------------------------------------------------------------------------------
# Real camera
# ----------------------------------------------------------------------------------------------------------------


class UVCCamera:
    def __init__(self, index: int = 1, capture_size=(1920, 1080), photo_size=(960, 540), autofocus: bool = True,
                 focus: Optional[float] = None, flush_frames: int = 5, settle_timeout_s: float = 3.0,
                 settle_tolerance: float = 0.05, save_full: bool = False):
        self.index = index
        self.capture_size = tuple(capture_size)
        self.photo_size = tuple(photo_size) if photo_size else None
        self.autofocus = autofocus
        self.focus = focus
        self.flush_frames = flush_frames
        self.settle_timeout_s = settle_timeout_s
        self.settle_tolerance = settle_tolerance
        self.save_full = save_full
        self.cap = None
        self.settings: dict = {}

    def open(self) -> "UVCCamera":
        import cv2
        backend = {"Darwin": cv2.CAP_AVFOUNDATION, "Linux": cv2.CAP_V4L2}.get(platform.system(), cv2.CAP_ANY)
        cap = cv2.VideoCapture(self.index, backend)
        if not cap.isOpened():
            raise RuntimeError(f"camera {self.index} did not open (see: python hardware/camera.py --list)")
        s = {"backend": cap.getBackendName() if hasattr(cap, "getBackendName") else str(backend)}
        s["set_width"] = bool(cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.capture_size[0]))
        s["set_height"] = bool(cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.capture_size[1]))
        s["set_buffersize_1"] = bool(cap.set(cv2.CAP_PROP_BUFFERSIZE, 1))
        if self.focus is not None:
            s["set_autofocus_off"] = bool(cap.set(cv2.CAP_PROP_AUTOFOCUS, 0))
            s["set_focus"] = bool(cap.set(cv2.CAP_PROP_FOCUS, float(self.focus)))
        else:
            s["set_autofocus_on"] = bool(cap.set(cv2.CAP_PROP_AUTOFOCUS, 1 if self.autofocus else 0))
        s["actual_size"] = [int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))]
        self.cap, self.settings = cap, s
        for _ in range(10):      # warm up: exposure and white balance adjust over the first frames
            cap.read()
        return self

    def close(self) -> None:
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def __enter__(self):
        return self.open()

    def __exit__(self, *exc):
        self.close()
        return False

    def capture(self) -> Photo:
        import cv2
        if self.cap is None:
            self.open()
        for _ in range(self.flush_frames):          # drop frames buffered before the move
            self.cap.grab()
        t0, last, history, frame = time.monotonic(), None, [], None
        while True:
            ok, bgr = self.cap.read()
            if not ok or bgr is None:
                raise RuntimeError(f"camera {self.index} returned no frame")
            frame = bgr
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            history.append(sharpness(gray[::2, ::2]))
            if len(history) >= 3:
                a, b, c = history[-3:]
                ref = max(c, 1e-6)
                if abs(a - c) / ref < self.settle_tolerance and abs(b - c) / ref < self.settle_tolerance:
                    break
            if time.monotonic() - t0 > self.settle_timeout_s:
                break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        png, size = to_png(rgb, self.photo_size)
        full = to_png(rgb, None)[0] if self.save_full else None
        meta = {"camera_index": self.index, "frame_px": [int(rgb.shape[1]), int(rgb.shape[0])],
                "focus_frames": len(history), "sharpness": round(history[-1], 2),
                "focus_settled": len(history) >= 3 and time.monotonic() - t0 <= self.settle_timeout_s,
                **self.settings}
        return Photo(png=png, full_png=full, size=size, meta=meta)


# ----------------------------------------------------------------------------------------------------------------
# Fake camera for tests and dry runs
# ----------------------------------------------------------------------------------------------------------------


class FakeCamera:
    """Draws what a downward pinhole camera beside the nozzle would see of a flat sheet with grid lines.

    The camera sits (dx, dy) mm from the nozzle, lens_mm above the nozzle tip, turned by turn_deg. The pin tip hangs
    pin_mm below the nozzle and is drawn as a red dot. Call set_nozzle(x, y, z) before capture()."""

    def __init__(self, capture_size=(1920, 1080), photo_size=(960, 540), hfov_deg: float = 70.0,
                 dx: float = 20.0, dy: float = 0.0, lens_mm: float = 10.0, turn_deg: float = 2.0,
                 pin_mm: float = 30.0, grid_x_mm=(0, 50, 100, 150, 200, 250), grid_y_mm=(5, 55, 105, 155, 205),
                 save_full: bool = False):
        self.w, self.h = capture_size
        self.photo_size = tuple(photo_size) if photo_size else None
        self.f = (self.w / 2) / math.tan(math.radians(hfov_deg) / 2)
        self.dx, self.dy, self.lens, self.turn = dx, dy, lens_mm, math.radians(turn_deg)
        self.pin = pin_mm
        self.grid_x, self.grid_y = list(grid_x_mm), list(grid_y_mm)
        self.save_full = save_full
        self.nozzle = (240.0, 105.0, 180.0)
        self.captures = 0

    def set_nozzle(self, x, y, z):
        self.nozzle = (float(x), float(y), float(z))

    def project(self, x, y, z):
        """Bed point (mm) -> pixel (u, v). Image right = +X, image down = -Y (front of the bed at the bottom)."""
        xn, yn, zn = self.nozzle
        cx, cy, cz = xn + self.dx, yn + self.dy, zn + self.lens
        depth = cz - z
        if depth <= 1e-3:
            return None
        ex, ey = x - cx, y - cy
        c, s = math.cos(self.turn), math.sin(self.turn)
        rx, ry = c * ex + s * ey, -s * ex + c * ey
        return (self.w / 2 + self.f * rx / depth, self.h / 2 - self.f * ry / depth)

    def render(self) -> np.ndarray:
        im = Image.new("RGB", (self.w, self.h), (90, 90, 90))          # off the print sheet
        d = ImageDraw.Draw(im)
        sheet = [self.project(x, y, 0) for x, y in ((0, 0), (250, 0), (250, 210), (0, 210))]
        if all(sheet):
            d.polygon(sheet, fill=(62, 72, 62))
        lw = max(2, int(round(self.f * 0.8 / max(self.nozzle[2] + self.lens, 1))))   # 0.8 mm wide lines
        for gx in self.grid_x:
            a, b = self.project(gx, 0, 0), self.project(gx, 210, 0)
            if a and b:
                d.line([a, b], fill=(205, 210, 195), width=lw)
        for gy in self.grid_y:
            a, b = self.project(0, gy, 0), self.project(250, gy, 0)
            if a and b:
                d.line([a, b], fill=(205, 210, 195), width=lw)
        tip = self.project(self.nozzle[0], self.nozzle[1], self.nozzle[2] - self.pin)
        nozzle = self.project(self.nozzle[0], self.nozzle[1], self.nozzle[2])
        if tip and nozzle:
            d.line([nozzle, tip], fill=(60, 60, 60), width=max(3, lw))
            r = max(4, lw * 2)
            d.ellipse([tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r], fill=(220, 0, 0))
        return np.asarray(im)

    def capture(self) -> Photo:
        self.captures += 1
        rgb = self.render()
        png, size = to_png(rgb, self.photo_size)
        full = to_png(rgb, None)[0] if self.save_full else None
        return Photo(png=png, full_png=full, size=size,
                     meta={"camera": "fake", "nozzle": list(self.nozzle), "frame_px": [self.w, self.h]})

    def open(self):
        return self

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


# ----------------------------------------------------------------------------------------------------------------
# Listing cameras
# ----------------------------------------------------------------------------------------------------------------


def list_cameras(probe: bool = False, max_index: int = 5) -> None:
    if platform.system() == "Darwin":
        try:
            out = subprocess.run(["system_profiler", "SPCameraDataType"], capture_output=True, text=True,
                                 timeout=20).stdout
            names = [ln.strip().rstrip(":") for ln in out.splitlines()
                     if ln.startswith("    ") and not ln.startswith("      ") and ln.strip().endswith(":")]
            print("cameras macOS knows about (not opened):")
            for n in names:
                print("  ", n)
            print("OpenCV index order usually follows this list, but check with --probe.")
        except Exception as e:
            print(f"system_profiler failed: {e}")
    elif platform.system() == "Linux":
        import glob
        print("video devices:", sorted(glob.glob("/dev/video*")))
    if probe:
        import cv2
        print("probing OpenCV indexes (this opens each camera briefly):")
        for i in range(max_index + 1):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ok, frame = cap.read()
                shape = None if frame is None else frame.shape[:2][::-1]
                print(f"  index {i}: opens, frame {'ok' if ok else 'none'}, size {shape}")
            else:
                print(f"  index {i}: does not open")
            cap.release()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Nozzle camera: list cameras or take one photo.")
    p.add_argument("--list", action="store_true")
    p.add_argument("--probe", action="store_true", help="with --list: open each index briefly")
    p.add_argument("--index", type=int, default=1, help="OpenCV camera index (the laptop's own camera is often 0)")
    p.add_argument("--snap", help="take one photo and save it to this PNG path")
    p.add_argument("--fake", action="store_true", help="use the synthetic camera (opens nothing)")
    p.add_argument("--focus", type=float, help="fixed focus value (Linux V4L2; usually ignored on macOS)")
    p.add_argument("--size", default="960x540", help="photo size WxH (default 960x540)")
    args = p.parse_args(argv)
    if args.list:
        list_cameras(args.probe)
        return 0
    if args.snap:
        size = tuple(int(v) for v in args.size.lower().split("x"))
        cam = FakeCamera(photo_size=size) if args.fake else UVCCamera(args.index, photo_size=size, focus=args.focus)
        with cam:
            photo = cam.capture()
        with open(args.snap, "wb") as fh:
            fh.write(photo.png)
        print(f"saved {args.snap} {photo.size} {photo.meta}")
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
