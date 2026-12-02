# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T15:12:06Z)

Initial theory: deck has dish with colonies (front/middle?), tubes+ethanol at back. Camera offset from nozzle unknown. Plan: high-altitude survey photos (z~180) at several XY to locate dish, rack, ethanol; calibrate camera offset via grid lines/pin; then vertical probe moves for heights (agar, tube liquid, ethanol), then assemble protocol with safety margins and minimal travel.

## Entry 2 (after experiment 1, 2026-12-02T15:14:22Z)

Result of exp1 (4 high photos @z=180). Findings: camera image is rotated: image up = +X, image left = +Y (plus ~3 deg tilt); ~2.6 px/mm at plate level. Pin appears fixed at pixel (33,313) => camera center sits ~(+1,-25) mm from nozzle XY, lens ~11mm above nozzle. Rough layout (robot mm): dish centre ~(107,75) radius ~44, 12 colonies; ethanol box opening ~X66-124, Y~155-192 centre ~(95,174) rim ~45 high (very rough); tubes tall (rim maybe ~100-125mm high!) at Y~174-189, T1 X~164, T2 X~197 (rough, from leaning perspective); rack gray behind. Theory: protocol = colony -> T1 -> ethanol -> colony2 -> T2 -> ethanol -> start; ethanol is left of T1, dish front-left. Next: lower photos over tubes/box at z=170 to refine XY and rim heights, then vertical probes for heights.

## Entry 3 (after experiment 3, 2026-12-02T15:18:02Z)

Exp2/3 results. Exp3: T1 liquid hit at nozzle z=135.45 when diving at (162.5,175.4) -> XY estimate of T1 fine; rim est ~124 tip height (nozzle 146.7) so liquid only ~11mm below rim. Box dive to z=60 (tip 37) got no ethanol event -> ethanol surface deeper than tip 37 (box rim est 45). Agar dive z=34 (tip 11.3) no touch -> agar top <11.3 (scale calc suggests ~9, nozzle touch ~31.7). Image geometry: pin pixel fixed (33,313); cam ~(0..+2,-25) from nozzle; image tilt ~3.5deg; scale at agar ~9.5px/mm at z=50. Colony estimates: A (134.2,86.6), B (135.0,78.3). Tube estimates T1 (162.5,175.4), T2 (195.5,175.2), box opening centre (91,176), extents X63-119,Y156-196; rack X126-225 Y154-200. Theory: full protocol feasible with travel height nozzle ~152-155 (tip>rim) near tubes. Next (exp4): run a full candidate protocol with exploratory dive depths (box dive to z=30, T2 dive z=131, colony pick z=30.5) to see which events fire.

## Entry 4 (after experiment 4, 2026-12-02T15:18:31Z)

Exp4: crashed in move 1 (colony A). Events: pin touched agar at nozzle z=32.66; picked colony C01 at 32.32; crash at z=31.72 (final pos 135.06,86.75). So XY of A (134.2,86.6) is right. Agar tip-touch ~32.66 (agar surface ~9.96 mm above bed), pick needs ~0.34 below the surface, crash ~0.94 below it. Narrow window: aim ~0.64 below surface -> z=32.0. Revised theory: agar is 'hard': penetration window about 0.3-0.9 mm. Rerun same full candidate with pick z=32.0 for both colonies.

## Entry 5 (after experiment 5, 2026-12-02T15:20:43Z)

Exp5 results: A pick OK at z=32.0 (touch 32.65, pick 32.44, no crash). T1 liquid 135.49 (consistent). Ethanol entered at nozzle z=51.03 (tip 28.3) at (91,165). Colony B (C08) touched 32.61 and picked at 32.32 but CRASHED at final pos z=32.25 - shallower than A's survived 32.0. Difference: approach slope. A came in steeply (0.7 mm horizontal per mm of descent), B at ~2 mm/mm. Hypothesis: crash is from lateral drag while embedded in the agar, not pure depth. Fix: approach each colony vertically (waypoint 3.5mm above, then straight down to z=32.05, then straight up). Also planned path with geometry: travel z=153 (tip ~130 vs rim est 124.8), approach tube via point >=12mm from centre then over the hole then vertical dive; box dip via waypoint (111,167,75) then vertical to 49.5 (surface 51.03), lift to (111,164,80) before leaving across the box front wall. Exp6: run this full path, with T2 dive probe to z=131 (liquid unknown).

## Entry 6 (after experiment 6, 2026-12-02T15:21:01Z)

Exp6: whole path ran with no crash, ended at start. Events: A pick (C01) touch 32.66/pick 32.23, T1 liquid 135.47, ethanol 51.03, B pick (C08) 32.67/32.38 -> vertical plunge fixed the B crash (supports lateral-drag hypothesis), second ethanol 51.07. BUT no liquid event in T2 for the dive to z=131 although no crash (pin went through the opening) => T2 liquid level is lower than tip 108.3 (different fill than T1 at tip 112.8). Exp7: same path with the T2 dive taken to z=100 to find the T2 liquid height; then exp8 as final validation with tuned T2 depth.

## Entry 7 (after experiment 7, 2026-12-02T15:21:45Z)

Exp7: no crash; T2 liquid found at nozzle z=123.43 (T1 135.46; so levels differ per tube). All other events as before; ended at start. So a valid protocol exists (exp7 path with T2 dip ~121.5). Remaining question = robustness of the colony pick depth: events show touch ~32.65, pick ~32.3 (0.34 below), crashes were at 0.94 below (steep slant, exp4) and 0.36 below (shallow slant, exp5 B), none with vertical plunges to 32.05. Drag hypothesis: crash only from lateral motion while embedded; if true a vertical plunge can go deeper safely and a deeper target (more margin for shorter-pin copies) is better. Exp8 (last credit): A plunge to 31.9 (candidate final), B plunge deep to 31.4 to test whether vertical depth alone crashes; T2 dip at 121.5. If B crashes I fall back to 32.0.

## Entry 8 (after experiment 8, 2026-12-02T15:22:22Z)

Exp8: no crash, all 8 events; A plunge to 31.9 and B plunge to 31.4 (1.2 mm below agar touch) both fine, so vertical depth is not what crashes; lateral drag while embedded is (supports hypothesis from exp4/5). T2 liquid 123.47 reproduced, dip at 121.5 worked. Final protocol = exp8 path with both pick z set to 31.7 (between tested 31.9 and 31.4; pick margin for short-pin copies, depth well within tested range), 23 real moves + padding with the start position to 200. Learned: camera image rotated 90deg (up=+X, left=+Y) with ~3.5deg tilt, pin at fixed pixel; colonies A(134.2,86.6)=C01, B(135,78.4)=C08; T1(162.5,175.4) liquid nozzle z 135.45; T2(195.5,175.2) liquid z 123.45; ethanol box dip at (111,167) surface z 51.0; agar touch z 32.65. Unresolved: rim height (~124.8 tip) only estimated from perspective, kept 153 travel height with ~5mm margin; robustness on the 16 perturbed copies untested (no budget); distance not optimised beyond a simple path (about 1000 mm).
