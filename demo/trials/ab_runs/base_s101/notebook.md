# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T15:12:06Z)

Initial theory: deck has dish with colonies (front/middle), rack with 2 tubes and ethanol box at back. Camera offset from nozzle unknown. Plan: survey with high-Z photos (z~150, safe) over a coarse grid to locate things using grid lines as mm reference, calibrate camera offset from grid lines; then single vertical descents to measure heights (agar, tube liquid, ethanol); then a compact protocol with margins.

## Entry 2 (after experiment 1, 2026-12-02T15:14:27Z)

Result exp1 (6 high photos, z=180): Camera is rotated: image up=+X, image right=-Y. Camera sits ~(-2,-23) mm from nozzle (pin tip seen at px (75,272) fixed). Sheet-level scale 2.38 px/mm; estimated lens ~8.7 mm above nozzle, f~449px (rough). Dish centre ~ (118,78) radius ~47 mm, agar/colony top ~10 mm high (from parallax between photos). 12 colonies; one near (125.4,76.7). Ethanol box roughly X 62-128, Y 154-195 (rough). Rack + 2 tubes at back right, X ~150-200, Y ~155-200, tubes lean in image (tall, rim maybe ~55 mm). Theory: tubes stacked along X; T1 smaller X. Next: descend on colony near dish centre to get agar/colony heights, and take lower photos over box and tubes.

## Entry 3 (after experiment 3, 2026-12-02T15:16:22Z)

Result exp2: vertical descent at (125.4,76.7): agar touched at nozzle z=32.7, picked colony C10 at 32.43, CRASHED at z~30.78 (agar ~1.9 mm thick, then dish floor). So pick window ~[31.1,32.4]; plan z~31.6 near dish centre. Calibration (XY via photo) confirmed: end photo shows tip on colony. Exp3 (two z=150 photos): tubes are tall: rim ~126 mm (from rim radius ratio between photos: tube radius ~6.9 mm, rack top ~57), box rim ~57, box opening ~50 (X) x 33 (Y), centre ~(94.6,174.2). Tube axes estimated T1 (157.2,172.1), T2 (195.3,171.0) (uncertain by ~2 mm because rim height/f enter). Next: exp4 descents into T2, T1, box to test XY and measure liquid heights.

## Entry 4 (after experiment 4, 2026-12-02T15:19:04Z)

Result exp4: no crash. Pin entered liquid in T1 at nozzle z=126.43, T2 at 121.18, ethanol at 50.62 (at my estimated XYs: T1 (157.2,172.1), T2 (195.3,171), ethanol (94.6,174.2)). So the photo-derived geometry (camera offset (-2,-23.4), lens ~9 mm above nozzle, f~449) works to within a couple mm. Descent to z=68 in tubes and z=45 in ethanol box produced no crash, so deep dips are safe. Pin tips of tubes: need to pass above tube rim (~126, est.) so use transit z=155 (tip 132) near tubes; exit/enter tubes vertically. Colony estimates from photo 2 (parallax-corrected scale 2.52 px/mm): a (129.0,104.6), b (119.4,100.3) are closest to tubes. Plan full protocol dry run (exp5): S -> a (pick at z 31.5) -> over T1 -> dip 124.9 -> over to box (dip 49.2) -> b pick -> T2 dip 119.6 -> box dip -> start. Theory update: tube/box heights (rim 126 / 57) rely on image ratios, only the liquid surfaces are measured.

## Entry 5 (after experiment 6, 2026-12-02T15:20:07Z)

Result exp5: slanted entry into agar crashed 0.8 mm below touch (colony C11 was picked at 32.18 first), final x=129.3 just before target -> lateral movement while in agar crashes; vertical dips are safe to at least 1.7 mm below touch (exp2 crash at 30.78 was a vertical push far below). Result exp6: full protocol with vertical agar dips (waypoint z=34.5, dip z=31.5, vertical lift) completed with no crash: C11 picked (touch 32.8, pick 32.5), T1 liquid at 126.43, ethanol 50.61, C12 picked (touch 32.79, pick 32.46), T2 liquid 121.05, ethanol 50.53, back at start. Margins vs rig errors: agar pick z 31.5 is ~1.0 below measured pick height and ~0.7 above the observed floor crash (30.78); tube dips 1.5 below liquid surface; ethanol dip 1.35 below; transit over tubes with tip ~132 (> rim est. 126, and 137/132 passed without crash). Unresolved: true rim heights (estimated from image ratios, only shown safe by passing), exact robustness on the 16 hidden copies (cannot test), possible small travel savings (~1330 mm total path) not pursued for safety. Submitting experiment-6 protocol.
