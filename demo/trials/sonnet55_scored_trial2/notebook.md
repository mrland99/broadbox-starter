# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T14:19:37Z)

Initial theory: deck has an agar dish with colonies, two tubes in a rack at the back (high Y), ethanol box beside rack. Camera offset/height/rotation unknown. Plan: (1) high-altitude photo sweep (z=180, safe from collisions) to locate objects using grid lines for scale; (2) vertical probes (single descent) to get heights of agar, tube liquid, ethanol; (3) assemble protocol: pick colony A, T1, ethanol, colony B, T2, ethanol, home. Keep photo count low (0.25 credit each).

## Entry 2 (after experiment 1, 2026-12-02T14:22:13Z)

Exp1 result (6 high photos at z=180): Camera is rotated 90deg: image up=+X, image right=-Y (u=400-f*(Y-Yl)/D, v=300-f*(X-Xl)/D). Fitted: lens ~ (nozX+1.2, nozY-25, nozZ+10.4), f~474px, bed scale ~2.49 px/mm at z=180. Pin tip always at pixel ~(125,313). Parallax between photos suggests: dish centre ~(120,80), radius ~43, rim height ~11; ethanol box roughly X 65-123, Y 152-191, rim ~38; rack top ~44; tubes tall (rim ~124), T1 ~(164,177), T2 ~(199,171) (rough, +-4mm). Colonies ~12 small discs in dish. Next: closer photos of dish, tubes, box for accurate coordinates, plus a vertical probe into the ethanol to get its liquid height. Theory: agar contact ~ nozzle z 41-44; a crash follows only a few mm below contact.

## Entry 3 (after experiment 3, 2026-12-02T14:24:44Z)

Exp2: photos gave good geometry. Calibration check vs grid lines in the dish photo agrees within ~0.5mm. Estimates: T1 (162.6,174.5), T2 (198.5,169.5), rim ~123.5 (nozzle-tip ~ rim, opening radius ~6.7mm, outer ~7.8); rack X137-220,Y155-190 top~44; ethanol opening X64-123,Y150-189, rim ~38; ethanol liquid at nozzle z 62.53 (tip 29.8) confirmed by probe at (94,172). Dish centre (120,80) r~43, rim ~11. Colonies i (134.7,96.3), k (123.1,101.3), etc.
Exp3 result: probe on colony i: touched agar at nozzle z=43.36, picked colony C12 at 43.07, CRASH at final z=41.31 (~2.05 below first contact). So window for picking is ~0.3-2.0 mm below agar contact; with tilt +-0.5/pin +-0.2 I'll target ~1.1-1.2 mm below contact => nozzle z ~42.2. Colony coordinates from photos were accurate (pick succeeded at first try). Tube probes in exp3 were not reached due to the crash. Next: full dry-run protocol with generous waypoints to probe tube liquid levels (down to z=50) and test colony k, ethanol dips at (116,160).

## Entry 4 (after experiment 4, 2026-12-02T14:25:52Z)

Exp4 result: diagonal approach to colony i (target z 42.2) -> touched agar 43.32, picked C12 at 43.03, but CRASHED at (134.85,96.31,42.44), i.e. only ~0.9 mm below contact, whereas the purely vertical probe (exp3) crashed ~2.05 below contact. Hypothesis: lateral motion while the tip is inside the agar/colony crashes (or an effective shallower limit for non-vertical entry). Revised plan: approach every colony with a purely vertical final descent from just above the surface (z~46) to ~42.25 and vertical lift back to 46 before any lateral move. Tube-liquid probes still not obtained; rerun the dry run with this fix.

## Entry 5 (after experiment 5, 2026-12-02T14:29:14Z)

Exp5 result: NO crash, full dry-run worked. Events: colony C12 picked at touch 43.29/pick 43.02 (vertical approach), T1 liquid entered at nozzle z 136.04, ethanol at 62.51, colony C06 (k) at 43.30/43.00, T2 liquid at 134.64, ethanol at 62.50, ended at start. Supports: crash in exp4 was due to lateral/diagonal motion into the agar (vertical entry/exit is safe). Pick event consistently occurs ~0.29-0.30 below first touch; crash ~2.05 below touch, so target depth ~1.15 below contact (z=42.15) gives margin +-0.8 for tilt/pin/position errors. Plan for candidate protocol (exp6): A=colony l (138.8,102.4) [untested, smaller colony], B=k; tube dips offset 2.5mm toward approach side, apex nozzle z=160 (tip 127.3 vs rim ~123.5), tube dips to 134.0 (T1) and 132.6 (T2), ethanol dips at (116.5,156) z=60.5, raised exits to clear box rim 38. Estimated length ~1090 mm. If l fails to pick, fall back to i (134.7,96.3).

## Entry 6 (after experiment 6, 2026-12-02T14:30:08Z)

Exp6 result: moves 1-18 all OK: colony l picked (C03, touch 43.30/pick 42.95, distinct from C06), T1 liquid 136.04, ethanol 62.59, colony k picked (C06; touch 43.27/pick 42.86), T2 liquid 134.64. CRASH in move 19 (T2 -> ethanol dip, straight descent line from (190,165,160) to (116.5,156,60.5)) at (140.16,158.9,nozzle 92.64) = tip z 59.9: pin hit the rack. My earlier estimate of rack top (44) was wrong; rack top is ~59.9 and its left edge ~X=140 (consistent with recomputed photo parallax with h=59.9: rack X 140-220, Y 155-186). Fix: route T2->ethanol via waypoints G (141,162,100) [tip 67 above rack], H (123.5,158,77) [above box wall: tip 44 vs rim 38], then dip (116.5,156,60.5). Remaining budget 1.75 -> one final verification run of the full corrected protocol, then submit.

## Entry 7 (after experiment 7, 2026-12-02T14:30:43Z)

Exp7 result: corrected full protocol ran with NO crash, correct event order: pick C03 (touch 43.29/pick 42.88), T1 liquid 136.04, ethanol 62.54, pick C06 (touch 43.40/pick 42.84), T2 liquid 134.72, ethanol 62.54, back at start (240,105,180). Learned: camera rotated 90deg (image up=+X, right=-Y), lens at nozzle+(1.2,-25,+10.4), f~474px; dish centre (120,80); colonies l (138.8,102.4) and k (123.1,101.3); T1 (162.6,174.5), T2 (198.5,169.5), rim tip~123.5, liquid tip heights 103.3/101.9; ethanol liquid tip 29.8, box opening X64-123,Y150-189 rim 38; rack top 59.9 (X140-220,Y155-186) - my first estimate (44) was wrong and cost one experiment; agar contact nozzle ~43.3, pick ~0.3-0.55 below, crash ~2.05 below contact when vertical and ~0.9 when approach is diagonal (so vertical entry/exit in the dish). Submission = this tested 22-move path (+ padding), est. length ~1090 mm. Unresolved: robustness on the 16 hidden copies is untested (pick depth margin ~+-0.7mm, dips 2mm below liquid, tube entry offset 2.5mm toward approach side within 6.7mm opening, rim clearance ~3.8mm); the path could be shortened further (lower apex, tighter waypoints) but I have only 0.75 credits left, so no further verification possible.
