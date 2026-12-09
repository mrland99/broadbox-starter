"""Helper for the nozzle-camera version of the reference strategy (called from probe_then_protocol.py; files
starting with an underscore are not strategies themselves). Written by the competing builder that won on the
local bench: 60 of 60 decks with 2 experiments each, using only describe(), the reports and the photo files.

Builder A: "overview first" strategy for the nozzle-camera colony picker.

Uses only describe(), run_experiment() reports and the photo files. Everything about the camera (offset beside the
nozzle, lens height, turn, focal length) and the deck (dish, colonies, tubes, ethanol box, their heights) is
calibrated from the photos (printed grid lines in known mm, the pin tip, multi-view triangulation) and from the
events of the experiments (touch and liquid heights).
"""
import io

import numpy as np
from PIL import Image

COL = {"sheet": (62, 72, 62), "grid": (205, 210, 195), "colony": (230, 110, 80), "agar": (245, 225, 150),
       "dish": (200, 170, 90), "tube": (30, 90, 200), "liquid": (150, 200, 255), "rack": (150, 150, 150),
       "wash": (0, 120, 110), "ethanol": (120, 220, 210), "pin": (60, 60, 60), "tip": (220, 0, 0),
       "bed": (90, 90, 90)}


# ----------------------------------------------------------------------------------------------- image helpers

def _left(b):
    """Experiments still affordable: experiments_left when BroadBox gives it, else from the credits left (a
    plain experiment costs 1 credit)."""
    v = b.get("experiments_left")
    if v is None:
        v = float(b.get("left", b.get("credits_left", 0)) or 0)
    return float(v)


def _settings(d):
    """The variant's public settings: under "settings" on the local bench, under "public" in BroadBox's describe()."""
    return d["settings"] if "settings" in d else d["public"]


def load(box, path):
    return np.asarray(Image.open(io.BytesIO(box.read_file(path))).convert("RGB")).astype(np.int16)


def cmask(im, name, tol=2):
    return np.all(np.abs(im - np.array(COL[name], np.int16)) <= tol, axis=2)


def components(mask):
    """Connected components (4-neighbour) by run-length union-find. Returns a list of dicts with area, centroid
    (pixel-centre coordinates, index + 0.5), bounding box and the runs (row, c0, c1) of each component."""
    H, W = mask.shape
    pad = np.zeros((H, W + 2), np.int8)
    pad[:, 1:-1] = mask
    d = np.diff(pad, axis=1)
    r1, c1 = np.nonzero(d == 1)
    r2, c2 = np.nonzero(d == -1)
    n = len(r1)
    if n == 0:
        return []
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    rs = np.searchsorted(r1, np.arange(H + 1))
    c1l, c2l = c1.tolist(), c2.tolist()
    for row in range(1, H):
        i, i1 = int(rs[row - 1]), int(rs[row])
        j, j1 = int(rs[row]), int(rs[row + 1])
        while i < i1 and j < j1:
            if c1l[i] < c2l[j] and c1l[j] < c2l[i]:
                a, b = find(i), find(j)
                if a != b:
                    parent[a] = b
            if c2l[i] < c2l[j]:
                i += 1
            else:
                j += 1
    roots = np.array([find(a) for a in range(n)])
    uniq, lab = np.unique(roots, return_inverse=True)
    ln = (c2 - c1).astype(float)
    area = np.bincount(lab, ln)
    sx = np.bincount(lab, (c1 + c2 - 1) * ln / 2.0)
    sy = np.bincount(lab, r1 * ln)
    out = []
    for k in range(len(uniq)):
        sel = lab == k
        out.append({"area": area[k], "u": sx[k] / area[k] + 0.5, "v": sy[k] / area[k] + 0.5,
                    "u0": int(c1[sel].min()), "u1": int(c2[sel].max()) - 1,
                    "v0": int(r1[sel].min()), "v1": int(r1[sel].max()),
                    "runs": (r1[sel], c1[sel], c2[sel])})
    out.sort(key=lambda b: -b["area"])
    return out


def touches_border(b, W, H, m=1):
    return b["u0"] <= m - 1 or b["v0"] <= m - 1 or b["u1"] >= W - m or b["v1"] >= H - m


def boundary_points(b):
    """Outline coordinates at the left and right ends of each run (enough for a circle fit). A filled polygon
    covers pixel i when its edge lies in [i, i + 1) (checked on drawings of known shapes), so an edge sits half
    a pixel beyond the centre of the last pixel on average: i + 0.5 for both ends."""
    r, c0, c1 = b["runs"]
    u = np.concatenate([c0 + 0.5, c1 - 0.5])
    v = np.concatenate([r + 0.5, r + 0.5])
    return u, v


# ----------------------------------------------------------------------------------------------- camera model

class Cam:
    """Pinhole looking straight down, clamped at (Dx, Dy) beside the nozzle, lens L above the nozzle, turned th,
    focal f pixels. Pixel (u, v): u right, v down; the image centre is (W/2, H/2)."""

    def __init__(self, p, W, H):
        self.p = np.asarray(p, float)
        self.W, self.H = W, H

    def proj(self, n, X, Y, Z):
        Dx, Dy, L, th, f = self.p
        k = f / (n[2] + L - np.asarray(Z, float))
        dx, dy = np.asarray(X, float) - n[0] - Dx, np.asarray(Y, float) - n[1] - Dy
        c, s = np.cos(th), np.sin(th)
        return self.W / 2 + k * (c * dx - s * dy), self.H / 2 - k * (s * dx + c * dy)

    def back(self, n, u, v, Z):
        Dx, Dy, L, th, f = self.p
        k = f / (n[2] + L - np.asarray(Z, float))
        a, b = (np.asarray(u, float) - self.W / 2) / k, -(np.asarray(v, float) - self.H / 2) / k
        c, s = np.cos(th), np.sin(th)
        return n[0] + Dx + c * a + s * b, n[1] + Dy - s * a + c * b

    def k(self, n, Z):
        return self.p[4] / (n[2] + self.p[2] - Z)

    def rays(self, n, u, v):
        """(alpha, beta) with X + alpha*h = xn + Dx + alpha*(zn + L): linear triangulation coefficients."""
        Dx, Dy, L, th, f = self.p
        a, b = (np.asarray(u, float) - self.W / 2) / f, -(np.asarray(v, float) - self.H / 2) / f
        c, s = np.cos(th), np.sin(th)
        return c * a + s * b, -s * a + c * b


def triangulate(cam, obs, h_fixed=None):
    """obs: list of (nozzle, u, v). Least squares (X, Y, h) (or (X, Y) at h_fixed). Returns (X, Y, h, resid_px)."""
    Dx, Dy, L = cam.p[0], cam.p[1], cam.p[2]
    A, rhs = [], []
    for n, u, v in obs:
        al, be = cam.rays(n, u, v)
        if h_fixed is None:
            A += [[1, 0, al], [0, 1, be]]
            rhs += [n[0] + Dx + al * (n[2] + L), n[1] + Dy + be * (n[2] + L)]
        else:
            A += [[1, 0], [0, 1]]
            rhs += [n[0] + Dx + al * (n[2] + L - h_fixed), n[1] + Dy + be * (n[2] + L - h_fixed)]
    sol = np.linalg.lstsq(np.array(A, float), np.array(rhs, float), rcond=None)[0]
    h = sol[2] if h_fixed is None else h_fixed
    res = []
    for n, u, v in obs:
        pu, pv = cam.proj(n, sol[0], sol[1], h)
        res.append(np.hypot(pu - u, pv - v))
    return float(sol[0]), float(sol[1]), float(h), np.array(res)


def robust_triangulate(cam, obs, tol=1.0, min_n=2, h_fixed=None):
    obs = list(obs)
    while len(obs) >= min_n:
        X, Y, h, res = triangulate(cam, obs, h_fixed)
        worst = int(np.argmax(res))
        if res[worst] <= tol or len(obs) == min_n:
            return X, Y, h, res, obs
        obs.pop(worst)
    return None


# ----------------------------------------------------------------------------------------------- calibration

def wrap(a, period):
    return (a + period / 2) % period - period / 2


def orientation(u, v):
    """Angle phi (radians, mod pi/2) of a grid's line normals: projections onto phi pile up into sharp peaks."""
    def score(phi):
        p = u * np.cos(phi) + v * np.sin(phi)
        h = np.bincount(np.floor(p - p.min()).astype(int))
        return float(np.sum(h.astype(float) ** 2))
    phis = np.radians(np.arange(0, 90, 0.5))
    best = phis[int(np.argmax([score(p) for p in phis]))]
    for step in (0.1, 0.02):
        cand = best + np.radians(np.arange(-5, 6) * step)
        best = cand[int(np.argmax([score(p) for p in cand]))]
    return best % (np.pi / 2)


def peaks(q, min_frac=0.25):
    """Sub-pixel positions of the lines along one projection axis q (grid pixel projections)."""
    lo = np.floor(q.min()) - 3
    h = np.bincount(np.floor(q - lo).astype(int)).astype(float)
    hs = np.convolve(h, np.ones(3), "same")
    thr = max(8.0, min_frac * hs.max())
    out = []
    i = 0
    while i < len(hs):
        if hs[i] >= thr and hs[i] == hs[max(0, i - 4):i + 5].max():
            sel = (q >= lo + i - 3) & (q < lo + i + 4)
            out.append((float(np.mean(q[sel])), int(sel.sum())))
            i += 5
        else:
            i += 1
    return out


def grid_spacing(pk_lists):
    """Common spacing of grid-line peaks (pixels) from lists of peak positions of one photo's two families."""
    diffs = []
    for pk in pk_lists:
        pos = sorted(p for p, _ in pk)
        diffs += [b - a for a, b in zip(pos, pos[1:]) if b - a > 15]
    if not diffs:
        return None
    s0 = min(diffs)
    # refine: every difference is a whole number of spacings
    num = sum(d for d in diffs if abs(d / s0 - round(d / s0)) < 0.15)
    den = sum(round(d / s0) for d in diffs if abs(d / s0 - round(d / s0)) < 0.15)
    return num / den


def calibrate(photos, s, pin, W, H, use_tip=True):
    """photos: list of dicts {n: nozzle (x,y,z), im: image}. Photo 0 and 1 must be at one height with the nozzle
    moved by DX0 in x between them. Returns Cam."""
    gx, gy = np.array(s["grid_x_mm"], float), np.array(s["grid_y_mm"], float)
    for ph in photos:
        m = cmask(ph["im"], "grid", 3)
        v, u = np.nonzero(m)
        ph["gu"], ph["gv"] = u + 0.0, v + 0.0         # lines: pixel index is the coordinate
        t = components(cmask(ph["im"], "tip", 3))
        ph["tip"] = (t[0]["u"], t[0]["v"]) if use_tip and t and t[0]["area"] >= 4 and not touches_border(t[0], W, H) else None
    A, B = photos[0], photos[1]
    phi = orientation(A["gu"], A["gv"])
    fams = []
    for ph_ang in (phi, phi + np.pi / 2):
        qa = A["gu"] * np.cos(ph_ang) + A["gv"] * np.sin(ph_ang)
        qb = B["gu"] * np.cos(ph_ang) + B["gv"] * np.sin(ph_ang)
        fams.append((ph_ang, peaks(qa), peaks(qb)))
    sp = grid_spacing([fams[0][1], fams[1][1]])
    dxm = B["n"][0] - A["n"][0]                       # nozzle x move between A and B (mm)

    def phase_shift(pa, pb):
        za = np.sum([w * np.exp(2j * np.pi * p / sp) for p, w in pa])
        zb = np.sum([w * np.exp(2j * np.pi * p / sp) for p, w in pb])
        return wrap(np.angle(zb / za) / (2 * np.pi) * sp, sp)
    shifts = [phase_shift(f[1], f[2]) for f in fams]
    ix = int(np.argmax(np.abs(shifts)))
    # x lines: q = c(u-W/2) - s(v-H/2) = k*dx; moving the nozzle by dxm shifts q of a fixed line by -k*dxm
    phx = fams[ix][0] if shifts[ix] * (-dxm) > 0 else fams[ix][0] + np.pi
    th = -phx
    c, sn = np.cos(th), np.sin(th)
    # spacing (k) in every photo, near the expectation from photo A
    ks, zs = [], []
    for ph in photos:
        qx = c * (ph["gu"] - W / 2) - sn * (ph["gv"] - H / 2)
        qy = -sn * (ph["gu"] - W / 2) - c * (ph["gv"] - H / 2)
        ph["qx"], ph["qy"] = qx, qy
        if len(qx) < 50:
            ph["k0"] = None
            continue
        spj = grid_spacing([peaks(qx), peaks(qy)])
        ph["k0"] = spj / 50.0 if spj else None
        if ph["k0"]:
            ks.append(ph["k0"])
            zs.append(ph["n"][2])
    ks, zs = np.array(ks), np.array(zs)
    if np.ptp(zs) > 5:
        sl, ic = np.polyfit(zs, 1.0 / ks, 1)          # 1/k = z/f + L/f
        f0, L0 = 1.0 / sl, ic / sl
    else:
        f0, L0 = None, None
    # offsets modulo 50 mm (circular means over the grid pixels)
    zx, zy = 0j, 0j
    for ph in photos:
        if not ph.get("k0"):
            continue
        zx += np.sum(np.exp(2j * np.pi * (ph["n"][0] + ph["qx"] / ph["k0"]) / 50.0))
        zy += np.sum(np.exp(2j * np.pi * (ph["n"][1] + ph["qy"] / ph["k0"] - gy[0]) / 50.0))
    Dx0 = -np.angle(zx) / (2 * np.pi) * 50.0 + gx[0]
    Dy0 = -np.angle(zy) / (2 * np.pi) * 50.0
    # Whole 50-mm steps: score where the print sheet is seen against where it would be.
    sub = []
    for ph in photos:
        if not ph.get("k0"):
            continue
        vv, uu = np.mgrid[2:H:6, 2:W:6]
        col = ph["im"][vv, uu]
        bed = np.all(np.abs(col - np.array(COL["bed"])) <= 2, axis=2)
        sheet = np.all(np.abs(col - np.array(COL["sheet"])) <= 2, axis=2) | np.all(
            np.abs(col - np.array(COL["grid"])) <= 3, axis=2)
        sub.append((ph, uu[bed | sheet] + 0.5, vv[bed | sheet] + 0.5, sheet[bed | sheet]))
    best = None
    for i in range(-5, 6):
        for j in range(-5, 6):
            Dx, Dy = Dx0 + 50 * i, Dy0 + 50 * j
            sc = 0
            for ph, uu, vv, on in sub:
                a, b = (uu - W / 2) / ph["k0"], -(vv - H / 2) / ph["k0"]
                X = ph["n"][0] + Dx + c * a + sn * b
                Y = ph["n"][1] + Dy - sn * a + c * b
                inside = (X >= 0) & (X <= 250) & (Y >= 0) & (Y <= 210)
                sc += np.sum(inside == on)
            if best is None or sc > best[0]:
                best = (sc, Dx, Dy)
    _, Dx, Dy = best
    if f0 is None or not np.isfinite(f0) or f0 <= 0:
        f0 = ks.mean() * (zs.mean() + 20.0)
        L0 = 20.0
    p = np.array([Dx, Dy, L0, th, f0], float)
    p = refine(p, photos, pin, gx, gy, W, H)
    return Cam(p, W, H)


def refine(p, photos, pin, gx, gy, W, H, iters=12):
    """Gauss-Newton on (Dx, Dy, L, th, f): grid-line pixels and pin-tip positions in every photo."""
    sub = []
    for ph in photos:
        if len(ph["gu"]) == 0:
            continue
        step = max(1, len(ph["gu"]) // 3000)
        sub.append((ph, ph["gu"][::step], ph["gv"][::step]))

    def resid(p, assign=None):
        Dx, Dy, L, th, f, ox, oy = p
        c, s = np.cos(th), np.sin(th)
        out, asg = [], []
        for idx, (ph, u, v) in enumerate(sub):
            n = ph["n"]
            k = f / (n[2] + L)
            qx = c * (u - W / 2) - s * (v - H / 2)
            qy = -s * (u - W / 2) - c * (v - H / 2)
            X = n[0] + Dx + qx / k
            Y = n[1] + Dy + qy / k
            if assign is None:
                ex = X - gx[np.argmin(np.abs(X[:, None] - gx[None]), axis=1)]
                ey = Y - gy[np.argmin(np.abs(Y[:, None] - gy[None]), axis=1)]
                isx = np.abs(ex) < np.abs(ey)
                lx = gx[np.argmin(np.abs(X[:, None] - gx[None]), axis=1)]
                ly = gy[np.argmin(np.abs(Y[:, None] - gy[None]), axis=1)]
                asg.append((isx, lx, ly))
            else:
                isx, lx, ly = assign[idx]
            # ox, oy: a constant pixel offset of each family of drawn lines (a wide line can sit up to a pixel to
            # one side of its true position, depending on how it was drawn)
            r = np.where(isx, (X - lx) * k - ox, (Y - ly) * k - oy)
            out.append(r)
        for ph in photos:
            if ph.get("tip") is None:
                continue
            kt = f / (L + pin)
            pu = W / 2 + kt * (c * (-Dx) - s * (-Dy))
            pv = H / 2 - kt * (s * (-Dx) + c * (-Dy))
            out.append(np.array([pu - ph["tip"][0], pv - ph["tip"][1]]) * 15.0)
        return np.concatenate(out), asg

    ntip = 2 * sum(1 for ph in photos if ph.get("tip") is not None)
    p = np.concatenate([np.asarray(p, float)[:5], [0.0, 0.0]])

    for outer in range(4):
        r, asg = resid(p)
        # drop gross outliers (pixels at the crossings or misassigned)
        keep = []
        for (isx, lx, ly), (ph, u, v) in zip(asg, sub):
            keep.append((isx, lx, ly))
        for _ in range(iters):
            r0, _ = resid(p, asg)
            Jc = []
            for i, e in enumerate([1e-3, 1e-3, 1e-3, 1e-6, 1e-2, 1e-3, 1e-3]):
                dp = np.zeros(7)
                dp[i] = e
                Jc.append((resid(p + dp, asg)[0] - r0) / e)
            J = np.array(Jc).T
            wgt = 1.0 / np.maximum(1.0, np.abs(r0) / 1.5)          # soft down-weighting of outliers
            if ntip:
                wgt[-ntip:] = 1.0
            Jw, rw = J * wgt[:, None], r0 * wgt
            step = np.linalg.lstsq(Jw, -rw, rcond=None)[0]
            p = p + step
            if np.all(np.abs(step) < [1e-4, 1e-4, 1e-4, 1e-7, 1e-3, 1e-4, 1e-4]):
                break
    refine.offsets = p[5:].copy()
    return p[:5]


# ----------------------------------------------------------------------------------------------- survey

SURVEY = [(244, 200, 200), (230, 200, 200), (190, 200, 200), (150, 200, 200), (110, 200, 200), (70, 200, 200),
          (30, 200, 200), (30, 115, 190), (130, 115, 180), (230, 110, 170), (200, 40, 120), (110, 35, 95)]
SURVEY_END = (30, 40, 80)


def run_survey(box):
    moves = [{"x": float(x), "y": float(y), "z": float(z), "photo": True} for x, y, z in SURVEY]
    moves.append({"x": float(SURVEY_END[0]), "y": float(SURVEY_END[1]), "z": float(SURVEY_END[2])})
    rep = box.run_experiment({"moves": moves})["report"]
    photos = [{"n": tuple(p["nozzle"]), "im": load(box, p["image"])} for p in rep["photos"]]
    fp = rep["final_position"]
    photos.append({"n": (float(fp[0]), float(fp[1]), float(SURVEY_END[2]) if rep["crashed_in_move"] is None
                         else float(fp[2])), "im": load(box, rep["end_photo"])})
    return rep, photos


# ----------------------------------------------------------------------------------------------- deck map

def blob_list(photos, names, W, H, min_area=12, border=True):
    out = []
    for j, ph in enumerate(photos):
        m = np.zeros(ph["im"].shape[:2], bool)
        for nm in names:
            m |= cmask(ph["im"], nm)
        for b in components(m):
            if b["area"] < min_area:
                continue
            if border and touches_border(b, W, H, 2):
                continue
            b["j"] = j
            out.append(b)
    return out


def find_objects(cam, photos, blobs, tol=1.5, min_views=3, hmin=-3.0, hmax=195.0):
    """Multi-view objects (horizontal flat tops) from blob centroids: pairs give hypotheses (X, Y, h); every
    hypothesis gathers the blobs that it reprojects onto; the best supported ones are kept."""
    nz = [ph["n"] for ph in photos]
    hyps = []
    for a in range(len(blobs)):
        for b in range(a + 1, len(blobs)):
            A, B = blobs[a], blobs[b]
            if A["j"] == B["j"]:
                continue
            if not (0.6 < A["area"] / B["area"] * (cam.k(nz[B["j"]], 0) / cam.k(nz[A["j"]], 0)) ** 2 < 3.0) and False:
                continue
            X, Y, h, res = triangulate(cam, [(nz[A["j"]], A["u"], A["v"]), (nz[B["j"]], B["u"], B["v"])])
            if res.max() < tol and hmin < h < hmax:
                hyps.append((X, Y, h))
    objs, used = [], set()
    scored = []
    for X, Y, h in hyps:
        sup = {}
        for i, bl in enumerate(blobs):
            pu, pv = cam.proj(nz[bl["j"]], X, Y, h)
            d = np.hypot(pu - bl["u"], pv - bl["v"])
            if d < 2 * tol and (bl["j"] not in sup or d < sup[bl["j"]][1]):
                sup[bl["j"]] = (i, d)
        scored.append((len(sup), X, Y, h, [i for i, _ in sup.values()]))
    scored.sort(key=lambda t: -t[0])
    for cnt, X, Y, h, members in scored:
        members = [i for i in members if i not in used]
        if len(members) < min_views:
            continue
        r = robust_triangulate(cam, [(nz[blobs[i]["j"]], blobs[i]["u"], blobs[i]["v"]) for i in members], tol=tol)
        if r is None:
            continue
        X, Y, h, res, obs = r
        if len(obs) < min_views:
            continue
        if any(np.hypot(X - o["X"], Y - o["Y"]) < 3 for o in objs):
            continue
        kept = [i for i in members if (nz[blobs[i]["j"]], blobs[i]["u"], blobs[i]["v"]) in obs]
        used |= set(kept)
        rad = np.median([np.sqrt(blobs[i]["area"] / np.pi) / cam.k(nz[blobs[i]["j"]], h) for i in kept])
        objs.append({"X": X, "Y": Y, "h": h, "n": len(obs), "res": float(res.max()), "r": float(rad),
                     "members": kept})
    return objs


def circle_fit(u, v):
    A = np.column_stack([u, v, np.ones_like(u)])
    bb = u ** 2 + v ** 2
    c = np.linalg.lstsq(A, bb, rcond=None)[0]
    cu, cv = c[0] / 2, c[1] / 2
    return cu, cv, np.sqrt(c[2] + cu ** 2 + cv ** 2)


def far_circle(b, W, H):
    """Centre of the top circle of an upright cylinder blob (walls + top): fit the boundary on the side facing away
    from the image centre, where the top rim forms the outline."""
    u, v = boundary_points(b)
    d = np.array([b["u"] - W / 2, b["v"] - H / 2])
    nd = np.linalg.norm(d)
    if nd < 1:
        return None
    d /= nd
    rel = np.column_stack([u - b["u"], v - b["v"]])
    rn = np.linalg.norm(rel, axis=1) + 1e-9
    keep = (rel @ d) / rn > 0.2
    if keep.sum() < 10:
        return None
    return circle_fit(u[keep], v[keep])


def map_deck(cam, photos, W, H):
    nz = [ph["n"] for ph in photos]
    deck = {}
    # tubes: the liquid seen through each tube's opening, drawn at the rim
    rng = np.random.default_rng(0)
    tubes = find_objects(cam, photos, circle_obs(photos, "liquid", W, H, rng), tol=1.5, min_views=2)
    tubes = sorted(tubes, key=lambda o: -o["n"])[:2]
    deck["tubes"] = sorted(tubes, key=lambda o: o["X"])
    eth = find_objects(cam, photos, blob_list(photos, ["ethanol"], W, H, min_area=100), tol=1.5)
    deck["wash"] = max(eth, key=lambda o: o["n"]) if eth else None
    if deck["wash"]:
        w = deck["wash"]
        xs, ys = [], []
        bl = blob_list(photos, ["ethanol"], W, H, min_area=100)
        for i in w["members"]:
            b = bl[i]
            u, v = boundary_points(b)
            X, Y = cam.back(nz[b["j"]], u, v, w["h"])
            xs.append((X.min(), X.max()))
            ys.append((Y.min(), Y.max()))
        w["x0"], w["x1"] = np.median([a for a, _ in xs]), np.median([b for _, b in xs])
        w["y0"], w["y1"] = np.median([a for a, _ in ys]), np.median([b for _, b in ys])
    agar = find_objects(cam, photos, circle_obs(photos, ["agar", "colony"], W, H, rng, min_area=400), tol=1.5,
                        min_views=2)
    deck["agar"] = max(agar, key=lambda o: o["n"]) if agar else None
    dish = find_objects(cam, photos, circle_obs(photos, ["dish", "agar", "colony"], W, H, rng, min_area=400,
                                                min_cover=0.25, far_only=True), tol=1.5, min_views=2)
    ah = deck["agar"]["h"] if deck["agar"] else 0.0
    dish = [o for o in dish if o["h"] > ah + 0.3 and (not deck["agar"] or o["r"] > deck["agar"]["r"])]
    dish = max(dish, key=lambda o: o["n"]) if dish else None
    if dish is None and deck["agar"]:
        # no clear view of the rim: assume a tall rim, well above the agar (only makes the travel safer)
        dish = dict(deck["agar"], h=deck["agar"]["h"] + 8.0, r=deck["agar"]["r"] + 3.0)
    deck["dish"] = dish
    deck["dish_rim"] = dish["h"] if dish else None
    # colonies on the agar surface
    if deck["agar"]:
        deck["colonies"] = find_colonies(cam, photos, deck["agar"], W, H)
    return deck


def find_colonies(cam, photos, agar, W, H):
    nz = [ph["n"] for ph in photos]
    h = agar["h"]
    bl = []
    for j, ph in enumerate(photos):
        cm = cmask(ph["im"], "colony")
        for b in components(cm):
            if touches_border(b, W, H, 2) or b["area"] < 2:
                continue
            X, Y = cam.back(nz[j], b["u"], b["v"], h)
            if np.hypot(X - agar["X"], Y - agar["Y"]) > agar["r"] + 1:
                continue
            b["j"] = j
            b["X"], b["Y"] = float(X), float(Y)
            bl.append(b)
    # cluster greedily by position at the agar height
    clusters = []
    for b in sorted(bl, key=lambda b: -cam.k(nz[b["j"]], h)):
        for c in clusters:
            if np.hypot(b["X"] - c["X"], b["Y"] - c["Y"]) < 1.2 and b["j"] not in c["js"]:
                c["m"].append(b)
                c["js"].add(b["j"])
                break
        else:
            clusters.append({"X": b["X"], "Y": b["Y"], "m": [b], "js": {b["j"]}})
    clusters = [c for c in clusters if len(c["m"]) >= 2]
    # joint fit: every colony's (X, Y) and one shared surface height
    nc = len(clusters)
    Dx, Dy, L = cam.p[0], cam.p[1], cam.p[2]
    rows, rhs = [], []
    for ci, c in enumerate(clusters):
        for b in c["m"]:
            al, be = cam.rays(nz[b["j"]], b["u"], b["v"])
            n = nz[b["j"]]
            r1 = np.zeros(2 * nc + 1)
            r1[2 * ci], r1[-1] = 1, al
            r2 = np.zeros(2 * nc + 1)
            r2[2 * ci + 1], r2[-1] = 1, be
            rows += [r1, r2]
            rhs += [n[0] + Dx + al * (n[2] + L), n[1] + Dy + be * (n[2] + L)]
    sol = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]
    hs = sol[-1]
    cols = []
    for ci, c in enumerate(clusters):
        X, Y = sol[2 * ci], sol[2 * ci + 1]
        res = [np.hypot(*(np.array(cam.proj(nz[b["j"]], X, Y, hs)) - [b["u"], b["v"]])) for b in c["m"]]
        rad = np.median([np.sqrt(b["area"] / np.pi) / cam.k(nz[b["j"]], hs) for b in c["m"]])
        areas = [b["area"] / cam.k(nz[b["j"]], hs) ** 2 for b in c["m"]]
        cols.append({"X": float(X), "Y": float(Y), "r": float(rad), "n": len(c["m"]), "res": float(max(res)),
                     "area_spread": float(np.ptp(areas) / np.mean(areas))})
    return {"h": float(hs), "list": cols}


def ransac_circle(u, v, rng, iters=300, thr=0.9, rmin=4.0):
    """Robust circle (cu, cv, r, inlier fraction, arc coverage) through boundary points with occluded parts."""
    n = len(u)
    if n < 12:
        return None
    best = None
    for _ in range(iters):
        i = rng.choice(n, 3, replace=False)
        try:
            cu, cv, r = circle_fit(u[i], v[i])
        except np.linalg.LinAlgError:
            continue
        if not np.isfinite(r) or r < rmin or r > 2000:
            continue
        d = np.abs(np.hypot(u - cu, v - cv) - r)
        cnt = int(np.sum(d < thr))
        if best is None or cnt > best[0]:
            best = (cnt, cu, cv, r)
    if best is None:
        return None
    _, cu, cv, r = best
    for _ in range(3):
        inl = np.abs(np.hypot(u - cu, v - cv) - r) < thr
        cu, cv, r = circle_fit(u[inl], v[inl])
    inl = np.abs(np.hypot(u - cu, v - cv) - r) < thr
    ang = np.arctan2(v[inl] - cv, u[inl] - cu)
    cover = len(np.unique(np.floor((ang + np.pi) / (2 * np.pi) * 36).astype(int))) / 36.0
    return cu, cv, r, inl.mean(), cover


def circle_obs(photos, names, W, H, rng, min_area=60, min_cover=0.4, far_only=False):
    """Circle observations of top discs of one colour: blobs (possibly cut by the frame or partly covered) fitted
    robustly; returns blob-like dicts with u, v (centre), rpx, j."""
    out = []
    for j, ph in enumerate(photos):
        m = np.zeros(ph["im"].shape[:2], bool)
        for nm in ([names] if isinstance(names, str) else names):
            m |= cmask(ph["im"], nm)
        for b in components(m):
            if b["area"] < min_area:
                continue
            u, v = boundary_points(b)
            ok = (u > 1) & (u < W - 1) & (v > 1) & (v < H - 1)
            if far_only:
                # the outline of an upright cylinder's top is its side facing away from the image centre
                dvec = np.array([b["u"] - W / 2, b["v"] - H / 2])
                if np.linalg.norm(dvec) > 20:
                    dvec /= np.linalg.norm(dvec)
                    ok &= ((u - b["u"]) * dvec[0] + (v - b["v"]) * dvec[1]) > 0
            fit = ransac_circle(u[ok], v[ok], rng)
            if fit is None:
                continue
            cu, cv, r, frac, cover = fit
            if cover < min_cover:
                continue
            out.append({"u": cu, "v": cv, "rpx": r, "j": j, "area": np.pi * r * r, "cover": cover})
    return out


# ----------------------------------------------------------------------------------------------- more of the deck

def walk(mask, p0, d, maxlen):
    """Pixels walked from p0 along unit direction d while mask is True; returns the distance to the first False."""
    H, W = mask.shape
    t = 0.0
    while t < maxlen:
        u, v = p0[0] + d[0] * t, p0[1] + d[1] * t
        iu, iv = int(np.floor(u)), int(np.floor(v))
        if iu < 0 or iv < 0 or iu >= W or iv >= H:
            return None
        if not mask[iv, iu]:
            return t
        t += 0.25
    return None


def deck_extras(cam, photos, deck, W, H):
    """Outer radius of the tubes, the rack's top height and footprint, the ethanol box's outer footprint."""
    nz = [ph["n"] for ph in photos]
    routs, hbs = [], []
    for j, ph in enumerate(photos):
        blue = cmask(ph["im"], "tube") | cmask(ph["im"], "liquid")
        for t in deck["tubes"]:
            cu, cv = cam.proj(nz[j], t["X"], t["Y"], t["h"])
            if not (5 < cu < W - 5 and 5 < cv < H - 5):
                continue
            o = np.array([W / 2, H / 2])
            vec = np.array([cu, cv]) - o
            dist = np.linalg.norm(vec)
            kt = cam.k(nz[j], t["h"])
            if dist < 3 * t["r"] * kt:
                continue
            d = vec / dist
            out = walk(blue, (cu, cv), d, 400)
            if out is None:
                continue
            r_out = out / kt
            if not (t["r"] < r_out < 2.5 * t["r"]):
                continue
            routs.append(r_out)
            near = walk(blue, (cu, cv), -d, dist)
            if near is None:
                continue
            e = dist - near                                   # distance from image centre to the near end
            rho = dist / kt
            if rho - r_out <= 1:
                continue
            kb = e / (rho - r_out)
            if kb <= 0:
                continue
            hbs.append(nz[j][2] + cam.p[2] - cam.p[4] / kb)
    deck["tube_rout"] = float(np.median(routs)) if routs else deck["tubes"][0]["r"] + 2.5
    hb = float(np.median(hbs)) if hbs else min(t["h"] for t in deck["tubes"]) - 40.0
    deck["rack_top"] = hb
    deck["rack_n"] = len(hbs)
    deck["rack_box"] = box_footprint(cam, photos, ["rack"], hb, W, H)
    deck["wash_box"] = box_footprint(cam, photos, ["wash", "ethanol"], deck["wash"]["h"], W, H)
    return deck


def box_footprint(cam, photos, names, h, W, H):
    """Footprint (x0, x1, y0, y1) of an upright box whose top is at height h. In a view, the outline of a side is
    the top's own edge when the camera sits inside that side (the wall on that side is then hidden), so each side
    is read only from such views, and not where the outline is cut by the frame."""
    nz = [ph["n"] for ph in photos]
    per = []
    for j, ph in enumerate(photos):
        m = np.zeros(ph["im"].shape[:2], bool)
        for nm in names:
            m |= cmask(ph["im"], nm)
        v, u = np.nonzero(m)
        if len(u) < 50:
            continue
        X, Y = cam.back(nz[j], u + 0.5, v + 0.5, h)
        edge = (u <= 1) | (u >= W - 2) | (v <= 1) | (v >= H - 2)
        cx, cy = nz[j][0] + cam.p[0], nz[j][1] + cam.p[1]
        ext = []
        for arr, fn in ((X, np.argmin), (X, np.argmax), (Y, np.argmin), (Y, np.argmax)):
            i = fn(arr)
            ext.append((float(arr[i]), bool(edge[i])))
        per.append((cx, cy, ext))
    if not per:
        return None
    est = [min(e[0][0] for _, _, e in per), max(e[1][0] for _, _, e in per),
           min(e[2][0] for _, _, e in per), max(e[3][0] for _, _, e in per)]
    for _ in range(2):
        new = []
        for side in range(4):
            vals = []
            for cx, cy, ext in per:
                val, clipped = ext[side]
                if clipped:
                    continue
                c = cx if side < 2 else cy
                inside = (c > est[side] + 3) if side % 2 == 0 else (c < est[side] - 3)
                if inside:
                    vals.append(val)
            if vals:
                new.append(min(vals) if side % 2 == 0 else max(vals))
            else:
                new.append(est[side])
        est = new
    return tuple(est)


# ----------------------------------------------------------------------------------------------- planning

RES = 0.5                                  # height-map cell (mm)
NX, NY = int(250 / RES) + 1, int(210 / RES) + 1


def maxfilter(a, r):
    """Rectangular max filter of half-width r cells (a number, or one per axis)."""
    rr = (r, r) if np.isscalar(r) else tuple(r)
    out = a.copy()
    for axis in (0, 1):
        src = out.copy()
        for k in range(1, rr[axis] + 1):
            sh = np.full_like(src, -1e9)
            if axis == 0:
                sh[k:, :] = src[:-k, :]
                out[:, :] = np.maximum(out, sh)
                sh = np.full_like(src, -1e9)
                sh[:-k, :] = src[k:, :]
            else:
                sh[:, k:] = src[:, :-k]
                out[:, :] = np.maximum(out, sh)
                sh = np.full_like(src, -1e9)
                sh[:, :-k] = src[:, k:]
            out[:, :] = np.maximum(out, sh)
    return out


MARGIN_H = 1.5
CLEAR_TIP = 1.0
CLEAR_AGAR = 0.6
BODY_HALF = 12.0


def heightmaps(deck, agar_h, body_half, margin_h=None):
    """Tip map (what the pin tip must stay above) and body map (what the camera body must stay above)."""
    margin_h = MARGIN_H if margin_h is None else margin_h
    gx, gy = np.meshgrid(np.arange(NX) * RES, np.arange(NY) * RES, indexing="ij")
    tip = np.zeros((NX, NY))
    body = np.zeros((NX, NY))
    rb = deck["rack_box"]
    if rb:
        sel = (gx >= rb[0]) & (gx <= rb[1]) & (gy >= rb[2]) & (gy <= rb[3])
        tip[sel] = np.maximum(tip[sel], deck["rack_top"])
        body[sel] = np.maximum(body[sel], deck["rack_top"])
    wb = deck["wash_box"]
    w = deck["wash"]
    sel = (gx >= wb[0]) & (gx <= wb[1]) & (gy >= wb[2]) & (gy <= wb[3])
    tip[sel] = np.maximum(tip[sel], w["h"])
    body[sel] = np.maximum(body[sel], w["h"])
    inner = (gx > w["x0"]) & (gx < w["x1"]) & (gy > w["y0"]) & (gy < w["y1"])
    tip[inner] = 0.0
    dish = deck["dish"]
    dd = np.hypot(gx - dish["X"], gy - dish["Y"])
    sel = dd <= dish["r"]
    tip[sel] = np.maximum(tip[sel], deck["dish_rim"])
    body[sel] = np.maximum(body[sel], deck["dish_rim"])
    ag = deck["agar"]
    tip[np.hypot(gx - ag["X"], gy - ag["Y"]) <= ag["r"]] = agar_h
    for t in deck["tubes"]:
        dd = np.hypot(gx - t["X"], gy - t["Y"])
        sel = dd <= deck["tube_rout"]
        tip[sel] = np.maximum(tip[sel], t["h"])
        body[sel] = np.maximum(body[sel], t["h"])
        tip[dd < t["r"]] = 0.0
    tipd = maxfilter(tip, int(round(margin_h / RES)))
    # the opening of a tube and the inside of the ethanol box stay open, shrunk by the margin
    for t in deck["tubes"]:
        tipd[np.hypot(gx - t["X"], gy - t["Y"]) < t["r"] - margin_h] = 0.0
    tipd[(gx > w["x0"] + margin_h) & (gx < w["x1"] - margin_h) & (gy > w["y0"] + margin_h) & (gy < w["y1"] - margin_h)] = 0.0
    bh = (body_half, body_half) if np.isscalar(body_half) else tuple(body_half)
    bodyd = maxfilter(body, (int(round((bh[0] + margin_h) / RES)), int(round((bh[1] + margin_h) / RES))))
    return tipd, bodyd


def lookup(m, x, y):
    i = np.clip(np.round(np.asarray(x) / RES).astype(int), 0, NX - 1)
    j = np.clip(np.round(np.asarray(y) / RES).astype(int), 0, NY - 1)
    return m[i, j]


class Planner:
    def __init__(self, deck, cam, pin, agar_h, body_half=None, clear_tip=None, clear_body=2.0, clear_agar=None):
        body_half = BODY_HALF if body_half is None else body_half
        clear_tip = CLEAR_TIP if clear_tip is None else clear_tip
        clear_agar = CLEAR_AGAR if clear_agar is None else clear_agar
        self.deck, self.pin = deck, pin
        self.D = cam.p[:2]
        self.L = cam.p[2]
        self.tip, self.body = heightmaps(deck, agar_h, body_half)
        self.ct, self.cb = clear_tip, clear_body
        self.agar_h, self.ca = agar_h, clear_agar
        ag = deck["agar"]
        self.agar = (ag["X"], ag["Y"], ag["r"] + 1.5)

    def terrain(self, x, y):
        """Lowest allowed tip height at (x, y)."""
        t = lookup(self.tip, x, y)
        inag = np.hypot(np.asarray(x) - self.agar[0], np.asarray(y) - self.agar[1]) < self.agar[2] - 3.0
        t = np.where(inag & (t <= self.agar_h + 1e-6), t + self.ca, t + self.ct)
        b = lookup(self.body, np.asarray(x) + self.D[0], np.asarray(y) + self.D[1]) + self.cb - self.pin - self.L
        return np.maximum(t, b)

    def body_ok(self, x, y, z_tip):
        return z_tip + self.pin + self.L >= lookup(self.body, x + self.D[0], y + self.D[1]) + self.cb

    def leg(self, A, B, step=0.25):
        """Shortest tip path from A to B within the vertical plane through them, over the terrain: the upper
        convex hull of the terrain profile. A, B: tip points (x, y, z). Returns the inner vertices."""
        A, B = np.asarray(A, float), np.asarray(B, float)
        dxy = B[:2] - A[:2]
        Dh = float(np.hypot(*dxy))
        if Dh < 1e-6:
            return []
        n = max(2, int(np.ceil(Dh / step)))
        sv = np.linspace(0, Dh, n + 1)
        x = A[0] + dxy[0] * sv / Dh
        y = A[1] + dxy[1] * sv / Dh
        T = self.terrain(x, y)
        # the ends belong to the stations themselves: let the endpoints stand where they are
        T[0], T[-1] = A[2], B[2]
        pts = list(zip(sv.tolist(), T.tolist()))
        hull = []
        for p in pts:
            while len(hull) >= 2:
                (x1, y1), (x2, y2) = hull[-2], hull[-1]
                if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:
                    hull.pop()
                else:
                    break
            hull.append(p)
        out = []
        for sv_, z in hull[1:-1]:
            out.append((A[0] + dxy[0] * sv_ / Dh, A[1] + dxy[1] * sv_ / Dh, z))
        return simplify(A, out, B)


def simplify(A, mids, B, tol=0.05):
    """Drop vertices that lie (almost) on the line between their neighbours, keeping the path above them."""
    pts = [tuple(A)] + list(mids) + [tuple(B)]
    changed = True
    while changed and len(pts) > 2:
        changed = False
        for i in range(1, len(pts) - 1):
            p, q, r = (np.array(pts[i - 1]), np.array(pts[i]), np.array(pts[i + 1]))
            t = np.dot(q - p, r - p) / max(np.dot(r - p, r - p), 1e-12)
            proj = p + t * (r - p)
            if np.linalg.norm(proj - q) < tol and proj[2] >= q[2] - 1e-9:
                pts.pop(i)
                changed = True
                break
    return pts[1:-1]


def path_length(points):
    p = np.asarray(points, float)
    return float(np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)))


def choose_colonies(deck, min_r=1.2, min_gap=1.0):
    agar = deck["agar"]
    cols = deck["colonies"]["list"]
    good = []
    for i, c in enumerate(cols):
        if c["r"] < min_r or c["n"] < 2 or c["res"] > 2.5 or c["area_spread"] > 0.35:
            continue
        if np.hypot(c["X"] - agar["X"], c["Y"] - agar["Y"]) > agar["r"] - 3.0:
            continue
        gap = min([np.hypot(c["X"] - o["X"], c["Y"] - o["Y"]) - c["r"] - o["r"] for j, o in enumerate(cols) if j != i]
                  + [99.0])
        if gap < min_gap:
            continue
        good.append(c)
    return good


def wash_candidates(deck, margin=4.0, n=7):
    w = deck["wash"]
    xs = np.linspace(w["x0"] + margin, w["x1"] - margin, n)
    ys = np.linspace(w["y0"] + margin, w["y1"] - margin, n)
    return [(float(x), float(y)) for x in xs for y in ys]


class Route:
    """Plans the full tip path for given heights, choosing the colony pair and the two wash points."""

    def __init__(self, pl, deck, start_tip):
        self.pl, self.deck, self.start = pl, deck, tuple(start_tip)

    def leg_len(self, A, B):
        mids = self.pl.leg(A, B)
        return path_length([A] + mids + [B]), mids

    def plan(self, colonies, pick_bottom, pick_exit, tube_dips, wash_z, exclude=()):
        t1, t2 = self.deck["tubes"]
        T1 = (t1["X"], t1["Y"], tube_dips[0])
        T2 = (t2["X"], t2["Y"], tube_dips[1])
        cols = [c for c in colonies if c.get("name") not in exclude]
        if len(cols) < 2:
            cols = [c for c in choose_colonies(self.deck, min_r=0.8, min_gap=0.3) if c.get("name") not in exclude]
        if len(cols) < 2:
            cols = [c for c in self.deck["colonies"]["list"] if c.get("name") not in exclude]
        E = {id(c): (c["X"], c["Y"], pick_exit) for c in cols}
        wc = [(x, y, wash_z) for x, y in wash_candidates(self.deck)]
        wc = [w for w in wc if self.pl.body_ok(w[0], w[1], w[2])] or wc
        L = self.leg_len
        vert = 2 * (pick_exit - pick_bottom)
        startA = {id(c): L(self.start, E[id(c)])[0] for c in cols}
        AtoT1 = {id(c): L(E[id(c)], T1)[0] for c in cols}
        BtoT2 = {id(c): L(E[id(c)], T2)[0] for c in cols}
        T1W = [L(T1, w)[0] for w in wc]
        T2W = [L(T2, w)[0] for w in wc]
        Wst = [L(w, self.start)[0] for w in wc]
        i2 = int(np.argmin(np.array(T2W) + np.array(Wst)))
        best = None
        for b in cols:
            WB = [T1W[i] + L(w, E[id(b)])[0] for i, w in enumerate(wc)]
            i1 = int(np.argmin(WB))
            for a in cols:
                if a is b:
                    continue
                tot = startA[id(a)] + AtoT1[id(a)] + WB[i1] + BtoT2[id(b)] + T2W[i2] + Wst[i2] + 2 * vert
                if best is None or tot < best[0]:
                    best = (tot, a, b, wc[i1], wc[i2])
        tot, a, b, w1, w2 = best
        # the dip may sit anywhere in the tube's opening: move it toward the way in and out
        open_r = max(0.0, t1["r"] - MARGIN_H - 0.7)

        def best_dip(T, t, before, after):
            cands = [T] + [(t["X"] + rr * np.cos(an), t["Y"] + rr * np.sin(an), T[2])
                           for rr in (open_r / 2, open_r) for an in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
            return min(cands, key=lambda q: L(before, q)[0] + L(q, after)[0])
        T1 = best_dip(T1, t1, E[id(a)], w1)
        T2 = best_dip(T2, t2, E[id(b)], w2)
        stations = [("pickA", (a["X"], a["Y"], pick_bottom), E[id(a)]), ("T1", T1, None), ("W1", w1, None),
                    ("pickB", (b["X"], b["Y"], pick_bottom), E[id(b)]), ("T2", T2, None), ("W2", w2, None)]
        pts, labels = [], []
        cur = self.start
        for name, bottom, exitp in stations:
            entry = exitp if exitp is not None else bottom
            mids = self.pl.leg(cur, entry)
            pts += mids + [entry]
            labels += [""] * len(mids) + [name if exitp is None else name + "_above"]
            if exitp is not None:
                pts += [bottom, exitp]
                labels += [name, name + "_up"]
            cur = entry
        mids = self.pl.leg(cur, self.start)
        pts += mids + [self.start]
        labels += [""] * len(mids) + ["start"]
        return {"pts": pts, "labels": labels, "a": a, "b": b, "w1": w1, "w2": w2,
                "length": path_length([self.start] + pts)}


def to_moves(tip_pts, pin, count=200):
    pts = [(x, y, z + pin) for x, y, z in tip_pts]
    pts = pts + [pts[-1]] * (count - len(pts))
    return [{"step": k + 1, "x": float(x), "y": float(y), "z": float(z)} for k, (x, y, z) in enumerate(pts)]


def read_events(rep, labels, pin):
    """What happened at each station of a protocol run."""
    out = {"crash": rep["crashed_in_move"], "agar": [], "picks": [], "T1": None, "T2": None, "wash": []}
    for e in rep["events"]:
        z = e["nozzle_z"] - pin
        txt = e["event"]
        if "touched the agar" in txt:
            out["agar"].append((e["move"], z))
        elif "picked up colony" in txt:
            out["picks"].append((e["move"], txt.split()[-1]))
        elif "liquid in T1" in txt:
            out["T1"] = z
        elif "liquid in T2" in txt:
            out["T2"] = z
        elif "ethanol" in txt:
            out["wash"].append((e["move"], z))
    return out


def deck_complete(deck):
    return (len(deck.get("tubes", [])) == 2 and deck.get("wash") is not None and deck.get("agar") is not None
            and deck.get("colonies") is not None and len(choose_colonies(deck)) >= 2)


def extra_photos(box, rows):
    """One more photo experiment (used only when the survey missed part of the deck)."""
    moves = [{"x": float(x), "y": float(y), "z": float(z), "photo": True} for x, y, z in rows[:12]]
    last = rows[min(12, len(rows) - 1)]
    moves.append({"x": float(last[0]), "y": float(last[1]), "z": float(last[2])})
    rep = box.run_experiment({"moves": moves})["report"]
    photos = [{"n": tuple(p["nozzle"]), "im": load(box, p["image"])} for p in rep["photos"]]
    if rep["crashed_in_move"] is None:
        photos.append({"n": (float(last[0]), float(last[1]), float(last[2])), "im": load(box, rep["end_photo"])})
    return photos


def play(box, rng):
    """Survey, map, run the protocol once with conservative depths, then hand in the protocol rebuilt with the
    measured heights. If anything in the analysis breaks, fall back to the last protocol that ran through."""
    play.debug = {}
    try:
        return _play(box)
    except Exception:
        good = [pl_ for pl_, ev in play.debug.get("log", []) if ev["crash"] is None]
        pin = float(box.describe()["public"]["pin_length_mm"])
        if good:
            return {"moves": to_moves(good[-1]["pts"], pin)}
        x, y, z = _settings(box.describe())["start_mm"]
        return {"moves": [{"step": k + 1, "x": float(x), "y": float(y), "z": float(z)} for k in range(200)]}


def _play(box):
    d = box.describe()
    s, pin = _settings(d), float(d["public"]["pin_length_mm"])
    W, H = s["ncam_image_px"]
    start = tuple(float(v) for v in s["start_mm"])
    start_tip = (start[0], start[1], start[2] - pin)
    budget = int(_left(d["budget"]))
    rep, photos = run_survey(box)
    cam = calibrate(photos, s, pin, W, H)
    deck = map_deck(cam, photos, W, H)
    if not deck_complete(deck):
        # a denser look at the back (tall things are seen only from nearly above) and over the front
        rows = [(x, 185, 200) for x in (18, 42, 66, 90, 114, 138, 162, 186, 210, 234)] + [(70, 60, 150), (180, 60, 150),
                                                                                        (125, 100, 200)]
        photos = photos + extra_photos(box, rows)
        cam = calibrate(photos, s, pin, W, H)
        deck = map_deck(cam, photos, W, H)
    deck = deck_extras(cam, photos, deck, W, H)
    for i, c in enumerate(deck["colonies"]["list"]):
        c["name"] = i
    agar_h = deck["colonies"]["h"]
    t1, t2 = deck["tubes"]
    w = deck["wash"]
    # what is known so far, and how carefully to plan
    known = {"agar": None, "T1": None, "T2": None, "wash": None}
    depth = {"T1": 40.0, "T2": 40.0, "wash": 25.0}
    stated = s.get("ncam_body_half_mm")
    excluded, ct = set(), CLEAR_TIP
    body_half = tuple(float(v) for v in stated) if stated else (BODY_HALF, BODY_HALF)
    final = None
    log = []
    last_ok = False
    plan_ = None
    for attempt in range(budget):
        ah = known["agar"] if known["agar"] is not None else agar_h
        pl = Planner(deck, cam, pin, ah, body_half=body_half, clear_tip=ct)
        route = Route(pl, deck, start_tip)
        dips = [known["T1"] - 1.0 if known["T1"] is not None else t1["h"] - depth["T1"],
                known["T2"] - 1.0 if known["T2"] is not None else t2["h"] - depth["T2"]]
        wz = known["wash"] - 1.0 if known["wash"] is not None else w["h"] - depth["wash"]
        pick_bottom = ah - (1.0 if known["agar"] is not None else 1.1)
        all_known = all(v is not None for v in known.values())
        plan_ = route.plan(choose_colonies(deck), pick_bottom, ah + 0.5, dips, wz, exclude=excluded)
        if all_known and last_ok:
            final = plan_                     # the run before went through every step; only the depths change
            break
        if _left(box.describe()["budget"]) <= 0:
            break
        pts = plan_["pts"][:40]
        rep2 = box.run_experiment({"moves": [{"x": float(x), "y": float(y), "z": float(z + pin)} for x, y, z in pts]})["report"]
        ev = read_events(rep2, plan_["labels"], pin)
        log.append((plan_, ev))
        play.debug["log"] = log
        if ev["agar"]:
            known["agar"] = float(np.mean([z for _, z in ev["agar"]]))
        for tname in ("T1", "T2"):
            if ev[tname] is not None:
                known[tname] = ev[tname]
            elif ev["crash"] is None:
                depth[tname] += 20.0
        if ev["wash"]:
            known["wash"] = ev["wash"][0][1]
        elif ev["crash"] is None:
            depth["wash"] += 10.0
        picked = [nm for _, nm in ev["picks"]]
        labels = plan_["labels"]
        ok_pick = (len(picked) == 2 and picked[0] != picked[1])
        last_ok = (ev["crash"] is None and ok_pick and ev["T1"] is not None and ev["T2"] is not None
                   and len(ev["wash"]) == 2)
        if last_ok and all_known:
            final = plan_                     # this exact protocol has just been run through
            break
        if last_ok:
            continue                          # verified: the next pass builds the final protocol
        if not ok_pick:
            # a descent that touched the agar without a pick: that colony is not where we think
            pa = labels.index("pickA") + 1
            pb = labels.index("pickB") + 1
            got = {m for m, _ in ev["picks"]}
            if ev["crash"] is None or ev["crash"] > pa:
                if pa not in got:
                    excluded.add(plan_["a"]["name"])
            if ev["crash"] is None or ev["crash"] > pb:
                if pb not in got:
                    excluded.add(plan_["b"]["name"])
        if ev["crash"] is not None:
            ct += 1.5
            body_half = (body_half[0] + 8.0, body_half[1] + 8.0)
    if final is None:
        final = plan_
    play.debug = {"deck": deck, "cam": cam, "log": log, "final": final, "known": known}
    return {"moves": to_moves(final["pts"], pin)}
