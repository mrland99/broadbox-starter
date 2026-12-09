import io

import numpy as np

from broadbox import File, not_comparable

# A simulated colony picker: a 3D printer with a floating pin, a fixed camera looking straight down at an agar dish
# on a smooth PEI print sheet with its printed grid lines, a rack holding two culture tubes, and an ethanol wash box. Every range and noise
# level that `instances` and `oracle` draw from is a hidden setting in private/variants.json, read through
# `variant` and `context.variant`.

IMAGE_W, IMAGE_H = 2000, 1600          # camera image size in pixels; (0, 0) is the top-left corner
STEP_MM = 0.25                         # spacing of the points checked along each move of a submitted protocol


def project(cam, x, y, z):
    """Pixel position of the robot point (x, y, z) in mm, for a pinhole camera looking straight down.

    A point closer to the camera looks farther from the image centre: the parallax that makes the raised agar
    surface look bigger and shifted compared with the flat grid printed on the print sheet.
    """
    dx, dy = x - cam["cx"], y - cam["cy"]
    c, s = np.cos(cam["turn"]), np.sin(cam["turn"])
    rx, ry = c * dx - s * dy, s * dx + c * dy
    scale = cam["focal"] / (cam["height"] - z)
    return IMAGE_W / 2 + scale * rx, IMAGE_H / 2 - scale * ry


def _tilt(angle, slope):
    """A plane tilt as a slope per mm in X and in Y, with its steepest slope `slope` in direction `angle`."""
    return [float(slope * np.cos(angle)), float(slope * np.sin(angle))]


def instances(seed, variant):
    # A variant with its own hidden salt draws different decks from the same seed, so one variant's published
    # numbers never describe another variant's deck.
    salt = variant.get("deck_salt")
    rng = np.random.default_rng([seed, int(salt)] if salt else seed)

    def jitter(p, size):
        return (np.asarray(p, float) + rng.uniform(-1, 1, 2) * size).tolist()

    nominal = np.array(variant["dish_nominal_mm"], float)
    dish = jitter(nominal, variant["dish_offset_mm"])
    surface = float(rng.uniform(*variant["surface_mm"]))
    dish_rim = surface + float(rng.uniform(*variant["dish_rim_above_agar_mm"]))
    height = float(rng.uniform(*variant["camera_height_mm"]))
    cam = {"cx": float(nominal[0] + rng.uniform(-1, 1) * variant["camera_offset_mm"]),
           "cy": float(nominal[1] + rng.uniform(-1, 1) * variant["camera_offset_mm"]),
           "height": height,
           "turn": float(np.radians(rng.uniform(-1, 1) * variant["camera_turn_deg"])),
           "focal": float(height * rng.uniform(*variant["px_per_mm"]))}

    names = variant["colonies"]
    spread, gap = variant["colony_spread_mm"], variant["colony_gap_mm"]
    centres = []
    while len(centres) < len(names):
        r, a = spread * np.sqrt(rng.uniform()), rng.uniform(0, 2 * np.pi)
        p = np.array(dish) + r * np.array([np.cos(a), np.sin(a)])
        if all(np.hypot(*(p - q)) >= gap for q in centres):
            centres.append(p)
    radii = rng.uniform(*variant["colony_radius_mm"], len(names))
    colonies = {n: {"x": float(p[0]), "y": float(p[1]), "r": float(r)} for n, p, r in zip(names, centres, radii)}

    rim = float(rng.uniform(*variant["tube_rim_mm"]))
    tubes = {}
    for name, p in variant["tubes_nominal_mm"].items():
        top = rim + float(rng.uniform(-1, 1) * variant["tube_rim_spread_mm"])
        tubes[name] = {"xy": jitter(p, variant["tube_offset_mm"]), "rim": top,
                       "liquid": top - float(rng.uniform(*variant["tube_liquid_below_rim_mm"])),
                       "bottom": top - variant["tube_depth_mm"]}
    box_rim = float(rng.uniform(*variant["wash_rim_mm"]))
    wash = {"xy": jitter(variant["wash_box_nominal_mm"], variant["wash_offset_mm"]), "rim": box_rim,
            "liquid": box_rim - float(rng.uniform(*variant["wash_liquid_below_rim_mm"]))}

    pin = round(float(rng.uniform(*variant["pin_length_mm"])), 1)
    hidden = {"dish": dish, "surface": surface, "camera": cam, "colonies": colonies, "tubes": tubes, "wash": wash,
              "pin": pin, "dish_rim": dish_rim}
    hidden["reference"] = {"moves": reference_protocol(hidden, variant)}
    if variant.get("image_only"):
        scale = float(rng.uniform(*variant["view_px_per_mm"]))
        jit = variant["view_offset_px"]
        hidden["view"] = {"s": scale, "ox": float(scale * 5 + rng.uniform(0, jit)),
                          "oy": float(scale * 215 + rng.uniform(0, jit)), "oz": float(scale * 230 + rng.uniform(0, jit)),
                          "top_size": [int(scale * 265 + jit), int(scale * 225 + jit)],
                          "side_size": [int(scale * 265 + jit), int(scale * 240 + jit)]}
    if variant.get("nozzle_camera"):
        # A small downward-looking camera clamped to the carriage beside the nozzle: it travels with the nozzle, at
        # an offset, lens height and turn that differ from setup to setup and are never shown.
        off = np.asarray(variant["ncam_offset_nominal_mm"], float) + rng.uniform(-1, 1, 2) * variant["ncam_offset_jitter_mm"]
        hfov = float(np.radians(rng.uniform(*variant["ncam_hfov_deg"])))
        w_px, h_px = variant["ncam_image_px"]
        hidden["ncam"] = {"dx": float(off[0]), "dy": float(off[1]),
                          "lens": float(rng.uniform(*variant["ncam_lens_above_nozzle_mm"])),
                          "turn": float(np.radians(variant["ncam_base_turn_deg"]
                                                   + rng.uniform(-1, 1) * variant["ncam_turn_deg"])),
                          "focal": float((w_px / 2) / np.tan(hfov / 2)), "size": [int(w_px), int(h_px)]}
    if variant.get("robust_copies"):
        # Hidden copies of this deck, each off by the stated real-rig errors: the printer's position, the pin's
        # length, a tilt of the agar surface and each tube's position. A protocol must also work on most of them.
        r_dish = variant["dish_radius_mm"]
        hidden["copies"] = [{"d": (rng.uniform(-1, 1, 3) * variant["rig_position_error_mm"]).tolist(),
                             "dpin": float(rng.uniform(-1, 1) * variant["rig_pin_error_mm"]),
                             "tilt": _tilt(rng.uniform(0, 2 * np.pi), rng.uniform(0, 1) * variant["rig_agar_tilt_mm"] / (2 * r_dish)),
                             "tubes": {n: (rng.uniform(-1, 1, 2) * variant["rig_tube_error_mm"]).tolist()
                                       for n in sorted(tubes)}}
                            for _ in range(int(variant["robust_copies"]))]
    if variant.get("nozzle_camera"):
        planned = planned_reference(hidden, variant)      # needs the camera mount drawn above
        if planned is not None:
            hidden["reference"] = {"moves": planned}
    public = {"colonies": names, "pin_length_mm": pin}
    if variant.get("heights_given"):
        public["heights_mm"] = {"agar_surface": round(surface, 1),
                                **{f"{n}_liquid": round(t["liquid"], 1) for n, t in tubes.items()},
                                "wash_liquid": round(wash["liquid"], 1)}
        r_out, r_dish = variant["tube_outer_radius_mm"], variant["dish_radius_mm"]
        hx, hy = variant["wash_half_size_mm"]

        def box(cx, cy, ax, ay, z0, z1):
            return {"x_min": round(cx - ax, 1), "x_max": round(cx + ax, 1),
                    "y_min": round(cy - ay, 1), "y_max": round(cy + ay, 1),
                    "z_min": round(z0, 1), "z_max": round(z1, 1)}
        public["boxes_mm"] = {**{n: box(*t["xy"], r_out, r_out, t["bottom"], t["rim"]) for n, t in tubes.items()},
                              "dish": box(*dish, r_dish + variant["dish_wall_mm"], r_dish + variant["dish_wall_mm"],
                                          0.0, dish_rim),
                              "wash_box": box(*wash["xy"], hx, hy, 0.0, box_rim),
                              "rack": {"x_min": variant["rack"][0], "x_max": variant["rack"][2], "y_min": variant["rack"][1],
                                       "y_max": variant["rack"][3], "z_min": 0.0, "z_max": variant["rack_top_mm"]}}
    return {"public": public, "hidden": hidden}


def reference_protocol(hidden, v):
    """A short protocol a planner with the true deck would run: travel just above the tallest thing, go straight down
    and up at each stop, dip just below each liquid surface, and use the pair of colonies that gives the shortest
    route."""
    tubes, w, cols = hidden["tubes"], hidden["wash"], hidden["colonies"]
    travel = max([t["rim"] for t in tubes.values()] + [w["rim"], hidden["dish_rim"], v["rack_top_mm"]]) + 1.5
    pick_z = hidden["surface"] - 1.1
    wash = (w["xy"][0], w["xy"][1], w["liquid"] - 1.0)
    start = np.array(v["start_mm"], float) - [0.2, 0.2, hidden["pin"] + 0.2]
    t1, t2 = (tubes[n] for n in sorted(tubes))

    def route(a, b):
        pts = []
        for c, t in ((cols[a], t1), (cols[b], t2)):
            for x, y, z in [(c["x"], c["y"], pick_z), (t["xy"][0], t["xy"][1], t["liquid"] - 1.0), wash]:
                pts += [(x, y, travel), (x, y, z), (x, y, travel)]
        pts.append(tuple(start))
        return pts

    def length(pts):
        p0 = np.array(v["start_mm"], float) - [0, 0, hidden["pin"]]
        return sum(np.linalg.norm(np.array(p) - q) for p, q in zip(pts, [p0] + [np.array(p) for p in pts[:-1]]))
    # Only colonies with room around them, so the pin cannot touch a neighbour.
    ok = [n for n in cols if min(np.hypot(cols[n]["x"] - c["x"], cols[n]["y"] - c["y"]) for m, c in cols.items() if m != n) > 3.5]
    points = min((route(a, b) for a in ok for b in ok if a != b), key=length)
    count = v["moves_count"]
    points += [points[-1]] * (count - len(points))
    # Moves are printer (nozzle) heights: the pin tip hangs `pin` mm below the nozzle.
    return [{"step": k + 1, "x": float(x), "y": float(y), "z": float(z + hidden["pin"])}
            for k, (x, y, z) in enumerate(points)]


def planned_reference(hidden, v):
    """The nozzle-camera version's reference: the route planner of the shipped reference strategy
    (strategies/_nozzle_camera_scan.py), given the true deck, the true camera mount and tight margins, so it plans
    the shortest safe route that strategy can find (straight diagonal legs lifted only over what is in the way, the
    camera body included). It is kept only if it finishes all seven steps without a crash and is shorter than the
    simple vertical-dip reference; otherwise that one is used. Returns the moves, or None."""
    import importlib.util
    import types
    from pathlib import Path
    try:
        spec = importlib.util.spec_from_file_location(
            "_ncam_planner", Path(__file__).resolve().parent / "strategies" / "_nozzle_camera_scan.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.MARGIN_H = 1.0                                    # true geometry, plus the stated rig errors
        tubes, w, k = hidden["tubes"], hidden["wash"], hidden["ncam"]
        hx, hy = v["wash_half_size_mm"]
        wall = v["wash_wall_mm"]
        rx0, ry0, rx1, ry1 = v["rack"]
        deck = {"rack_box": [rx0, rx1, ry0, ry1], "rack_top": v["rack_top_mm"],
                "wash_box": [w["xy"][0] - hx, w["xy"][0] + hx, w["xy"][1] - hy, w["xy"][1] + hy],
                "wash": {"h": w["rim"], "x0": w["xy"][0] - hx + wall, "x1": w["xy"][0] + hx - wall,
                         "y0": w["xy"][1] - hy + wall, "y1": w["xy"][1] + hy - wall},
                "dish": {"X": hidden["dish"][0], "Y": hidden["dish"][1], "r": v["dish_radius_mm"] + v["dish_wall_mm"]},
                "dish_rim": hidden["dish_rim"],
                "agar": {"X": hidden["dish"][0], "Y": hidden["dish"][1], "r": v["dish_radius_mm"]},
                "tubes": [{"X": tubes[n]["xy"][0], "Y": tubes[n]["xy"][1], "h": tubes[n]["rim"],
                           "r": v["tube_inner_radius_mm"]} for n in sorted(tubes)],
                "tube_rout": v["tube_outer_radius_mm"],
                "colonies": {"list": [{"X": c["x"], "Y": c["y"], "r": c["r"], "n": 99, "res": 0.0,
                                       "area_spread": 0.0, "name": n} for n, c in hidden["colonies"].items()]}}
        cam = types.SimpleNamespace(p=[k["dx"], k["dy"], k["lens"]])
        surface = hidden["surface"]
        start_tip = (v["start_mm"][0], v["start_mm"][1], v["start_mm"][2] - hidden["pin"])
        dips = [tubes[n]["liquid"] - 1.0 for n in sorted(tubes)]

        def length(ms):
            pos, total = np.array(v["start_mm"], float), 0.0
            for m in ms:
                q = np.array([m["x"], m["y"], m["z"]], float)
                total += float(np.linalg.norm(q - pos))
                pos = q
            return total
        need = (v["robust_min_ok"] / max(1, len(hidden.get("copies") or [1]))) if hidden.get("copies") else 0.0
        best = None
        # Margins from tight to safe: keep the shortest route that works on the deck and on enough hidden copies.
        for margin_h, clear_tip, clear_body, exit_up, depth in ((0.5, 0.4, 0.6, 0.3, 0.9), (0.7, 0.6, 0.8, 0.4, 1.0),
                                                                (1.0, 0.8, 1.0, 0.6, 1.1)):
            mod.MARGIN_H = margin_h
            pl = mod.Planner(deck, cam, hidden["pin"], surface, body_half=tuple(v["ncam_body_half_mm"]),
                             clear_tip=clear_tip, clear_body=clear_body, clear_agar=0.6)
            plan = mod.Route(pl, deck, start_tip).plan(mod.choose_colonies(deck), surface - depth, surface + exit_up,
                                                       dips, w["liquid"] - 1.0)
            pts = list(plan["pts"])
            pts[-1] = start_tip                               # park exactly at the start
            moves = mod.to_moves(pts, hidden["pin"], count=v["moves_count"])
            events, crash = run_protocol(hidden, v, moves)
            done, pure = milestones(events, sorted(tubes))
            if crash or done < 6 or not pure:
                continue
            if need and robust_fraction(hidden, v, moves) < need - 1e-9:
                continue
            if best is None or length(moves) < length(best):
                best = moves
        if best is None:
            return None
        return best if length(best) < length(hidden["reference"]["moves"]) else None
    except Exception:                                         # the simple reference stays
        return None


# --- The deck as solids and liquids -------------------------------------------------------------------------------

def floor_at(hidden, v, x, y):
    """The height of the first solid the pin meets when lowered at (x, y), and what it is."""
    for name, t in hidden["tubes"].items():
        d = np.hypot(x - t["xy"][0], y - t["xy"][1])
        if d < v["tube_inner_radius_mm"]:
            return t["bottom"], f"bottom of {name}"
        if d <= v["tube_outer_radius_mm"]:
            return t["rim"], f"rim of {name}"
    rx0, ry0, rx1, ry1 = v["rack"]
    if rx0 <= x <= rx1 and ry0 <= y <= ry1:
        return v["rack_top_mm"], "rack"
    w = hidden["wash"]
    hx, hy = v["wash_half_size_mm"]
    dx, dy = abs(x - w["xy"][0]), abs(y - w["xy"][1])
    if dx <= hx and dy <= hy:
        wall = v["wash_wall_mm"]
        return (w["rim"], "wash box wall") if (dx > hx - wall or dy > hy - wall) else (v["wash_floor_mm"], "wash box")
    d = np.hypot(x - hidden["dish"][0], y - hidden["dish"][1])
    if d <= v["dish_radius_mm"]:
        tilt = hidden.get("tilt")
        if tilt:
            return hidden["surface"] + tilt[0] * (x - hidden["dish"][0]) + tilt[1] * (y - hidden["dish"][1]), "agar"
        return hidden["surface"], "agar"
    if d <= v["dish_radius_mm"] + v["dish_wall_mm"]:
        return hidden["dish_rim"], "dish wall"
    return 0.0, "bed"


def liquid_at(hidden, v, x, y):
    """The liquid surface height at (x, y), and which liquid, or (None, None)."""
    for name, t in hidden["tubes"].items():
        if np.hypot(x - t["xy"][0], y - t["xy"][1]) < v["tube_inner_radius_mm"]:
            return t["liquid"], name
    w = hidden["wash"]
    hx, hy = v["wash_half_size_mm"]
    wall = v["wash_wall_mm"]
    if abs(x - w["xy"][0]) < hx - wall and abs(y - w["xy"][1]) < hy - wall:
        return w["liquid"], "wash"
    return None, None


# --- Square-on images (the image-only version) ----------------------------------------------------------------------

COLOURS = {"sheet": (62, 72, 62), "grid": (205, 210, 195), "rack": (150, 150, 150), "tube": (30, 90, 200),
           "tube_liquid": (150, 200, 255), "wash": (0, 120, 110), "ethanol": (120, 220, 210), "dish": (200, 170, 90),
           "agar": (245, 225, 150), "colony": (230, 110, 80), "nozzle": (255, 140, 0), "pin": (60, 60, 60),
           "tip": (220, 0, 0), "side_bg": (235, 235, 235), "bed": (90, 90, 90)}


def render_views(hidden, v, x, y, z_tip):
    """Two square-on PNG images: from straight above, and from the front. Both share one scale (pixels per mm)
    and one horizontal offset, so a robot X lands on the same image column in both."""
    from PIL import Image, ImageDraw
    view, pin, c = hidden["view"], hidden["pin"], COLOURS
    s, ox, oy, oz = view["s"], view["ox"], view["oy"], view["oz"]

    def col(px):
        return ox + s * px

    top = Image.new("RGB", tuple(view["top_size"]), c["sheet"])
    d = ImageDraw.Draw(top)

    def row(py):
        return oy - s * py

    def disc(cx, cy, r, fill, outline=None, width=1):
        d.ellipse([col(cx - r), row(cy + r), col(cx + r), row(cy - r)], fill=fill, outline=outline, width=width)

    def box(x0, y0, x1, y1, fill):
        d.rectangle([col(x0), row(y1), col(x1), row(y0)], fill=fill)
    for gx in v["grid_x_mm"]:
        for gy0 in np.arange(v["grid_y_mm"][0], v["grid_y_mm"][-1], 6.0):
            d.line([col(gx), row(gy0), col(gx), row(min(gy0 + 3.0, v["grid_y_mm"][-1]))], fill=c["grid"], width=1)
    for gy in v["grid_y_mm"]:
        for gx0 in np.arange(v["grid_x_mm"][0], v["grid_x_mm"][-1], 6.0):
            d.line([col(gx0), row(gy), col(min(gx0 + 3.0, v["grid_x_mm"][-1])), row(gy)], fill=c["grid"], width=1)
    rx0, ry0, rx1, ry1 = v["rack"]
    box(rx0, ry0, rx1, ry1, c["rack"])
    for t in hidden["tubes"].values():
        disc(*t["xy"], v["tube_outer_radius_mm"], c["tube"])
        disc(*t["xy"], v["tube_inner_radius_mm"], c["tube_liquid"])
    w, (hx, hy), wall = hidden["wash"], v["wash_half_size_mm"], v["wash_wall_mm"]
    box(w["xy"][0] - hx, w["xy"][1] - hy, w["xy"][0] + hx, w["xy"][1] + hy, c["wash"])
    box(w["xy"][0] - hx + wall, w["xy"][1] - hy + wall, w["xy"][0] + hx - wall, w["xy"][1] + hy - wall, c["ethanol"])
    disc(*hidden["dish"], v["dish_radius_mm"] + v["dish_wall_mm"], c["dish"])
    disc(*hidden["dish"], v["dish_radius_mm"], c["agar"])
    for k in hidden["colonies"].values():
        disc(k["x"], k["y"], k["r"], c["colony"])
    disc(x, y, 4.0, None, outline=c["nozzle"], width=2)
    d.ellipse([col(x) - 2, row(y) - 2, col(x) + 2, row(y) + 2], fill=c["tip"])

    side = Image.new("RGB", tuple(view["side_size"]), c["side_bg"])
    d = ImageDraw.Draw(side)

    def zrow(pz):
        return oz - s * pz

    def sbox(x0, z0, x1, z1, fill=None, outline=None, width=1):
        d.rectangle([col(x0), zrow(z1), col(x1), zrow(z0)], fill=fill, outline=outline, width=width)
    sbox(-5, -5, 255, 0, fill=c["bed"])
    sbox(rx0, 0, rx1, v["rack_top_mm"], fill=c["rack"])                       # back row first
    for t in hidden["tubes"].values():
        ro, ri = v["tube_outer_radius_mm"], v["tube_inner_radius_mm"]
        sbox(t["xy"][0] - ri, max(t["bottom"], 0.0), t["xy"][0] + ri, t["liquid"], fill=c["tube_liquid"])
        sbox(t["xy"][0] - ro, max(t["bottom"], 0.0), t["xy"][0] + ro, t["rim"], outline=c["tube"], width=2)
    sbox(w["xy"][0] - hx + wall, v["wash_floor_mm"], w["xy"][0] + hx - wall, w["liquid"], fill=c["ethanol"])
    sbox(w["xy"][0] - hx, 0, w["xy"][0] + hx, w["rim"], outline=c["wash"], width=2)
    dx, r_out = hidden["dish"][0], v["dish_radius_mm"] + v["dish_wall_mm"]
    sbox(dx - r_out, 0, dx + r_out, hidden["dish_rim"], fill=c["dish"])          # the dish is in front
    sbox(dx - v["dish_radius_mm"], 1.0, dx + v["dish_radius_mm"], hidden["surface"], fill=c["agar"])
    nozzle = z_tip + pin
    sbox(x - 5, nozzle, x + 5, nozzle + 15, fill=c["nozzle"])
    d.line([col(x), zrow(nozzle), col(x), zrow(z_tip)], fill=c["pin"], width=max(1, int(round(s * 0.8))))
    d.ellipse([col(x) - 2, zrow(z_tip) - 2, col(x) + 2, zrow(z_tip) + 2], fill=c["tip"])

    out = []
    for im in (top, side):
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        out.append(buf.getvalue())
    return out


# --- The camera beside the nozzle (the nozzle-camera version) ---------------------------------------------------------

def ncam_project(hidden, xn, yn, zn, x, y, z):
    """Pixel position of the robot point (x, y, z) seen by the nozzle camera when the nozzle is at (xn, yn, zn), or
    None when the point is not below the lens. A pinhole looking straight down: nearer things look bigger."""
    k = hidden["ncam"]
    depth = zn + k["lens"] - z
    if depth <= 0.5:
        return None
    dx, dy = x - (xn + k["dx"]), y - (yn + k["dy"])
    c, s = np.cos(k["turn"]), np.sin(k["turn"])
    rx, ry = c * dx - s * dy, s * dx + c * dy
    f = k["focal"] / depth
    w, h = k["size"]
    return w / 2 + f * rx, h / 2 - f * ry


def _hull(points):
    """Convex hull of 2-D points (monotone chain), as a list of points."""
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def render_nozzle_photo(hidden, v, xn, yn, zn):
    """What the camera beside the nozzle sees with the nozzle at (xn, yn, zn): a flat-coloured perspective picture.
    Each object is drawn as its walls (the hull of its outline at its base and at its top) and then its top surface,
    lowest objects first, so taller things cover what lies behind them."""
    from PIL import Image, ImageChops, ImageDraw
    c, pin = COLOURS, hidden["pin"]
    im = Image.new("RGB", tuple(hidden["ncam"]["size"]), c["bed"])
    d = ImageDraw.Draw(im)

    def P(x, y, z):
        return ncam_project(hidden, xn, yn, zn, x, y, z)

    top_of_view = zn + hidden["ncam"]["lens"] - 1.0          # nothing at or above the lens can be pictured

    def poly(outline_xy, z, fill):
        if z > top_of_view:
            return
        pts = [P(x, y, z) for x, y in outline_xy]
        if all(p is not None for p in pts):
            d.polygon([(float(a), float(b)) for a, b in pts], fill=fill)

    def walls(outline_xy, z0, z1, fill):
        z1 = min(z1, top_of_view)
        if z1 <= z0:
            return
        pts = [P(x, y, z) for z in (z0, z1) for x, y in outline_xy]
        if all(p is not None for p in pts):
            hull = _hull([(round(float(a), 2), round(float(b), 2)) for a, b in pts])
            if len(hull) >= 3:
                d.polygon(hull, fill=fill)

    def circle(cx, cy, r, n=72):
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        return list(zip(cx + r * np.cos(a), cy + r * np.sin(a)))

    def rect(x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    poly(rect(0, 0, 250, 210), 0.0, c["sheet"])                                    # the print sheet
    for gx in v["grid_x_mm"]:
        a, b = P(gx, v["grid_y_mm"][0], 0.0), P(gx, v["grid_y_mm"][-1], 0.0)
        if a and b:
            d.line([a, b], fill=c["grid"], width=2)
    for gy in v["grid_y_mm"]:
        a, b = P(v["grid_x_mm"][0], gy, 0.0), P(v["grid_x_mm"][-1], gy, 0.0)
        if a and b:
            d.line([a, b], fill=c["grid"], width=2)
    dish, r_in = hidden["dish"], v["dish_radius_mm"]
    r_out = r_in + v["dish_wall_mm"]
    w, (hx, hy), wall = hidden["wash"], v["wash_half_size_mm"], v["wash_wall_mm"]
    rx0, ry0, rx1, ry1 = v["rack"]
    ro, ri = v["tube_outer_radius_mm"], v["tube_inner_radius_mm"]
    things = [(hidden["dish_rim"], "dish"), (w["rim"], "wash"), (v["rack_top_mm"], "rack")]
    things += [(t["rim"], name) for name, t in hidden["tubes"].items()]

    def draw_object(what):
        if what == "dish":
            walls(circle(*dish, r_out), 0.0, hidden["dish_rim"], c["dish"])
            poly(circle(*dish, r_out), hidden["dish_rim"], c["dish"])
            poly(circle(*dish, r_in), hidden["surface"], c["agar"])
            for k in hidden["colonies"].values():
                poly(circle(k["x"], k["y"], k["r"], 36), hidden["surface"], c["colony"])
        elif what == "wash":
            outer = rect(w["xy"][0] - hx, w["xy"][1] - hy, w["xy"][0] + hx, w["xy"][1] + hy)
            walls(outer, 0.0, w["rim"], c["wash"])
            poly(outer, w["rim"], c["wash"])
            poly(rect(w["xy"][0] - hx + wall, w["xy"][1] - hy + wall, w["xy"][0] + hx - wall, w["xy"][1] + hy - wall),
                 w["rim"], c["ethanol"])
        elif what == "rack":
            walls(rect(rx0, ry0, rx1, ry1), 0.0, v["rack_top_mm"], c["rack"])
            poly(rect(rx0, ry0, rx1, ry1), v["rack_top_mm"], c["rack"])
        else:
            t = hidden["tubes"][what]
            walls(circle(*t["xy"], ro), v["rack_top_mm"], t["rim"], c["tube"])
            poly(circle(*t["xy"], ro), t["rim"], c["tube"])
            poly(circle(*t["xy"], ri), t["rim"], c["tube_liquid"])

    # The pin, drawn in depth order with everything else: a piece is covered by anything taller drawn after it, and
    # the part of the pin inside a tube, the ethanol box or the dish shows only through that container's opening.
    f_tip = hidden["ncam"]["focal"] / (hidden["ncam"]["lens"] + pin)
    pin_w, tip_r = max(2, int(round(0.8 * f_tip))), max(2.0, 0.6 * f_tip)
    container = None
    for name, t in hidden["tubes"].items():
        if np.hypot(xn - t["xy"][0], yn - t["xy"][1]) < ri:
            container = (t["rim"], circle(*t["xy"], ri))
    if abs(xn - w["xy"][0]) < hx - wall and abs(yn - w["xy"][1]) < hy - wall:
        container = (w["rim"], rect(w["xy"][0] - hx + wall, w["xy"][1] - hy + wall, w["xy"][0] + hx - wall, w["xy"][1] + hy - wall))
    if np.hypot(xn - dish[0], yn - dish[1]) < r_in:
        container = (hidden["dish_rim"], circle(*dish, r_in))

    def draw_pin(z_hi, z_lo, with_tip, clip=None):
        a, b = P(xn, yn, z_hi), P(xn, yn, z_lo)
        if not (a and b):
            return
        mask = Image.new("L", im.size, 0)
        md = ImageDraw.Draw(mask)
        md.line([a, b], fill=255, width=pin_w)
        tmask = Image.new("L", im.size, 0)
        if with_tip:
            ImageDraw.Draw(tmask).ellipse([b[0] - tip_r, b[1] - tip_r, b[0] + tip_r, b[1] + tip_r], fill=255)
        if clip is not None:
            z_open, outline = clip
            pts = [P(x, y, z_open) for x, y in outline]
            if not all(pts):
                return
            cm = Image.new("L", im.size, 0)
            ImageDraw.Draw(cm).polygon([(float(u), float(q)) for u, q in pts], fill=255)
            mask = ImageChops.multiply(mask, cm)
            tmask = ImageChops.multiply(tmask, cm)
        im.paste(c["pin"], mask=mask)
        if with_tip:
            im.paste(c["tip"], mask=tmask)

    z_top, z_tip = zn, zn - pin
    items = [(top, 0, ("obj", what)) for top, what in things]
    lowest_free = z_tip
    if container and z_tip < container[0]:
        lowest_free = min(container[0], z_top)
        items.append((container[0] + 1e-6, 1, ("pin", (lowest_free, z_tip, True, container))))
    edges = list(np.arange(z_top, lowest_free, -1.0)) + [lowest_free]
    for hi, lo in zip(edges[:-1], edges[1:]):
        items.append((lo, 1, ("pin", (hi, lo, lo == z_tip, None))))
    for _, _, (kind, payload) in sorted(items, key=lambda t: (t[0], t[1])):
        if kind == "obj":
            draw_object(payload)
        else:
            draw_pin(*payload)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def camera_hit(hidden, v, x, y, z_tip):
    """With the nozzle-camera version, the camera body travels beside the nozzle and can hit things too: returns
    what it hit, or None. The body is a box whose bottom face is at the lens; its whole footprint is tested against
    each object (a tube or the dish by the distance from its centre to the footprint, the rack and the ethanol box by
    overlap; the camera may never enter the ethanol box)."""
    k = hidden.get("ncam")
    if not k:
        return None
    bz = z_tip + hidden["pin"] + k["lens"]
    tallest = max([t["rim"] for t in hidden["tubes"].values()] + [hidden["wash"]["rim"], hidden["dish_rim"], v["rack_top_mm"]])
    if bz >= tallest:
        return None
    if bz < 0.0:
        return "bed"
    hx, hy = v["ncam_body_half_mm"]
    cx, cy = x + k["dx"], y + k["dy"]
    x0, x1, y0, y1 = cx - hx, cx + hx, cy - hy, cy + hy

    def gap_to_rect(px, py):
        return np.hypot(max(x0 - px, 0.0, px - x1), max(y0 - py, 0.0, py - y1))

    def overlaps(ax0, ay0, ax1, ay1):
        return ax0 < x1 and x0 < ax1 and ay0 < y1 and y0 < ay1
    for name, t in hidden["tubes"].items():
        if bz < t["rim"] and gap_to_rect(*t["xy"]) < v["tube_outer_radius_mm"]:
            return f"rim of {name}"
    rx0, ry0, rx1, ry1 = v["rack"]
    if bz < v["rack_top_mm"] and overlaps(rx0, ry0, rx1, ry1):
        return "rack"
    w, (whx, why) = hidden["wash"], v["wash_half_size_mm"]
    if bz < w["rim"] and overlaps(w["xy"][0] - whx, w["xy"][1] - why, w["xy"][0] + whx, w["xy"][1] + why):
        return "wash box wall"
    if bz < hidden["dish_rim"] and gap_to_rect(*hidden["dish"]) < v["dish_radius_mm"] + v["dish_wall_mm"]:
        return "dish wall"
    return None


# --- One experiment -----------------------------------------------------------------------------------------------

def oracle(request, hidden, context):
    """One experiment: the nozzle starts at the start position and follows the requested moves until it finishes or
    the pin first hits something. Back come what happened on the way, where the pin ended, and what the camera
    (heights_given) or the two cameras (image_only) see there."""
    v, pin = context.variant, hidden["pin"]
    rng = context.rng()
    events, crash, _, end = trace(hidden, v, request["moves"])

    def height(h):
        return round(float(h + pin + rng.normal(0, v["height_noise_mm"])), 2)   # printer Z of the nozzle
    words = {"agar": "the pin tip touched the agar", "wash": "the pin tip entered the ethanol"}
    log = []
    for kind, what, k, p in events:
        text = words.get(kind) or (f"the pin picked up colony {what}" if kind == "pick"
                                   else f"the pin tip entered the liquid in {what}")
        log.append({"move": k + 1, "event": text, "nozzle_z": height(p[2])})
    x, y, z_tip = (float(c) for c in end)
    report = {"events": log,
              "crashed_in_move": (crash[0] + 1 if crash else None),
              "final_position": [round(x, 2), round(y, 2), height(z_tip)]}
    if v.get("nozzle_camera"):
        # Photos from the camera beside the nozzle: one at the end of every completed move marked "photo" (at most
        # ncam_max_photos), and always one where the nozzle ended.
        moves = request["moves"]
        done = len(moves) if crash is None else crash[0]
        photos = []
        for k in range(done):
            m = moves[k]
            if m.get("photo") and len(photos) < v["ncam_max_photos"]:
                photos.append({"move": k + 1, "nozzle": [float(m["x"]), float(m["y"]), float(m["z"])],
                               "image": File(f"photo_move{k + 1:02d}.png",
                                             render_nozzle_photo(hidden, v, m["x"], m["y"], m["z"]), "image/png")})
        report["photos"] = photos
        report["end_photo"] = File("photo_end.png", render_nozzle_photo(hidden, v, x, y, z_tip + pin), "image/png")
        return report
    if v.get("image_only"):
        top, side = render_views(hidden, v, x, y, z_tip)
        report["top_image"] = File("top.png", top, "image/png")
        report["side_image"] = File("side.png", side, "image/png")
        return report

    cam, noise = hidden["camera"], v["pixel_noise"]

    def px(px_x, px_y, px_z):
        u, w = project(cam, px_x, px_y, px_z)
        return [round(float(u + rng.normal(0, noise)), 1), round(float(w + rng.normal(0, noise)), 1)]
    tip = px(x, y, z_tip)
    hide = v["dish_radius_mm"] + v["dish_wall_mm"] + 1.0
    grid = []
    for gx in v["grid_x_mm"]:
        for gy in v["grid_y_mm"]:
            if np.hypot(gx - hidden["dish"][0], gy - hidden["dish"][1]) <= hide:
                continue
            u, w = px(gx, gy, 0.0)
            if 0 <= u <= IMAGE_W and 0 <= w <= IMAGE_H:
                grid.append({"x_mm": float(gx), "y_mm": float(gy), "u": u, "v": w})
    colonies = {}
    scale = cam["focal"] / (cam["height"] - hidden["surface"])
    for name, c in hidden["colonies"].items():
        u, w = px(c["x"], c["y"], hidden["surface"])
        colonies[name] = {"u": u, "v": w, "diameter": round(float(2 * c["r"] * scale + rng.normal(0, noise)), 1)}
    report.update({"pin_tip_px": tip if (0 <= tip[0] <= IMAGE_W and 0 <= tip[1] <= IMAGE_H) else None,
                   "grid_px": grid, "colonies_px": colonies})
    return report


# --- Scoring a protocol -------------------------------------------------------------------------------------------

def trace(hidden, v, moves):
    """Follow the pin tip along the moves, in straight lines from the start position, until the first crash.

    Returns (events, crash, crash_tip, end_tip). Each event is (kind, what, move index, tip position): "agar" when
    the tip first enters the agar, "pick" for a colony, "dip" for a tube's liquid, "wash" for the ethanol. `crash`
    is (move index, reason) or None; `crash_tip` is where the tip was then; `end_tip` where it ended.
    """
    tip = np.array([0.0, 0.0, hidden["pin"]])                    # moves give the nozzle; follow the pin tip
    pos = np.array(v["start_mm"], float) - tip
    events, in_liquid, entry, picked_here = [], None, None, set()
    for k, m in enumerate(moves):
        target = np.array([m["x"], m["y"], m["z"]], float) - tip
        n = max(1, int(np.ceil(np.linalg.norm(target - pos) / STEP_MM)))
        for i in range(1, n + 1):
            p = pos + (target - pos) * i / n
            x, y, z = p
            hit = camera_hit(hidden, v, x, y, z)
            if hit:
                return events, (k, f"the camera hit the {hit}"), p, p
            floor, what = floor_at(hidden, v, x, y)
            if what == "agar" and z < floor:
                if entry is None:
                    entry, picked_here = (x, y), set()
                    events.append(("agar", None, k, (x, y, floor)))
                if z < floor - v["agar_max_depth_mm"]:
                    return events, (k, "the pin went through the agar to the dish floor"), p, p
                if np.hypot(x - entry[0], y - entry[1]) > v["agar_drag_mm"]:
                    return events, (k, "the pin was dragged sideways through the agar"), p, p
                if z <= floor - v["pick_depth_mm"][0]:
                    for name, c in hidden["colonies"].items():
                        if name not in picked_here and np.hypot(x - c["x"], y - c["y"]) <= c["r"]:
                            picked_here.add(name)
                            events.append(("pick", name, k, tuple(p)))
                continue
            entry = None
            if z < floor - 1e-9:
                return events, (k, f"the pin hit the {what}"), np.array([x, y, floor]), np.array([x, y, floor])
            level, liquid = liquid_at(hidden, v, x, y)
            if level is not None and z < level:
                if in_liquid != liquid:
                    in_liquid = liquid
                    events.append(("wash" if liquid == "wash" else "dip", None if liquid == "wash" else liquid,
                                   k, (x, y, level)))
            else:
                in_liquid = None
        pos = target
    return events, None, None, pos


def run_protocol(hidden, v, moves):
    """Replay a submitted protocol: the events that matter for scoring, and why it crashed, if it did."""
    events, crash, _, _ = trace(hidden, v, sorted(moves, key=lambda m: m.get("step", 0)))
    kept = [(kind, what) for kind, what, _, _ in events if kind != "agar"]
    return kept, (f"move {crash[0] + 1}: {crash[1]}" if crash else None)


def milestones(events, tube_names):
    """Count the steps of pick, tube, wash, pick another, other tube, wash, reached in that order."""
    first, second = tube_names
    done, picked, pin = 0, None, set()
    tubes = {first: set(), second: set()}
    for kind, what in events:
        if kind == "pick":
            pin.add(what)
        elif kind == "wash":
            pin = set()
        elif kind == "dip":
            tubes[what] |= pin
            pin |= tubes[what]
        # The protocol advances only on the step it expects next.
        if done == 0 and kind == "pick" and len(pin) == 1:
            done, picked = 1, what
        elif done == 1 and kind == "dip" and what == first and tubes[first] == {picked}:
            done = 2
        elif done == 2 and kind == "wash":
            done = 3
        elif done == 3 and kind == "pick" and len(pin) == 1 and what != picked:
            done, picked = 4, what
        elif done == 4 and kind == "dip" and what == second and tubes[second] == {picked}:
            done = 5
        elif done == 5 and kind == "wash":
            done = 6
    pure = len(tubes[first]) == 1 and len(tubes[second]) == 1 and not (tubes[first] & tubes[second])
    return done, pure


def perturbed(hidden, copy):
    """The deck as one hidden copy has it: another pin length, tubes moved, the agar tilted."""
    out = dict(hidden)
    out["pin"] = hidden["pin"] + copy["dpin"]
    out["tubes"] = {n: dict(t, xy=[t["xy"][0] + copy["tubes"][n][0], t["xy"][1] + copy["tubes"][n][1]])
                    for n, t in hidden["tubes"].items()}
    out["tilt"] = copy["tilt"]
    return out


def robust_fraction(hidden, v, moves):
    """The fraction of the hidden copies of the deck on which the protocol, with the printer off by that copy's
    position error, still does the six steps in order with no crash."""
    copies = hidden.get("copies") or []
    if not copies:
        return 1.0
    ok = 0
    for c in copies:
        shifted = [dict(m, x=m["x"] + c["d"][0], y=m["y"] + c["d"][1], z=m["z"] + c["d"][2]) for m in moves]
        events, crash = run_protocol(perturbed(hidden, c), v, shifted)
        done, pure = milestones(events, sorted(hidden["tubes"]))
        ok += int(done >= 6 and pure and not crash)
    return ok / len(copies)


def evaluate(hidden, submission, context):
    v = context.variant
    events, crash = run_protocol(hidden, v, submission["moves"])
    done, pure = milestones(events, sorted(hidden["tubes"]))
    # Moves that change the pin's position; repeated positions (used to fill unused steps) are free.
    pos, used, distance = np.array(v["start_mm"], float), 0, 0.0
    for m in sorted(submission["moves"], key=lambda m: m.get("step", 0)):
        target = np.array([m["x"], m["y"], m["z"]], float)
        step = float(np.linalg.norm(target - pos))
        if step > 1e-6:
            used += 1
            distance += step
        pos = target
    parked = bool(np.linalg.norm(pos - np.array(v["start_mm"], float)) <= v["park_tolerance_mm"])
    if done == 6 and parked and not crash:
        done = 7
    finished = done == 7
    robust = robust_fraction(hidden, v, submission["moves"]) if finished else 0.0
    if finished and hidden.get("copies") and robust * len(hidden["copies"]) < v["robust_min_ok"] - 1e-9:
        finished = False                                      # works on this deck only by luck
    return {"robust_success": robust,
            "moves_used": float(used if finished else len(submission["moves"])),
            "distance_mm": distance if finished else float(v["failed_distance_mm"]),   # a failure counts as a huge distance
            # A protocol that fails counts as one more experiment than the budget allows.
            "experiments_used": float(len(getattr(context, "log", None) or [])) if finished
            else float(v["experiment_budget"] + 1),
            "protocol_steps": done / 7, "crashed": 1.0 if crash else 0.0, "tubes_pure": 1.0 if pure else 0.0}
