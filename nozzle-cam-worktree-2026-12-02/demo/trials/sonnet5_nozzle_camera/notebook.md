# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T10:00:09Z)

Initial theory: Start at (240,105,180). Deck: dish with colonies somewhere, tubes+ethanol box at back (high Y). Plan: take a photo from start at high Z (180) to see the camera offset and rough layout, then a few photos at different high positions to map the deck; then vertical descents to measure heights (agar, colony, tube liquid, ethanol). Camera is offset from nozzle by unknown amount; calibrate using grid lines (known mm) and image scale vs Z. Be careful of camera body crashing (12 mm half box) - keep high when traveling.

## Entry 2 (after experiment 2, 2026-12-02T10:01:56Z)

Results exp1-2: Camera image: up=+X, left=+Y (rotated 90deg). Pin seen at constant pixel (100,332); principal point (400,300). Calibrated from grid lines: scale s=f/(z_nozzle+c-h) px/mm with f~499, c~6.6 (lens ~6.6mm above nozzle z). Camera lens at nozzle + (+2.8, -27.0) in (X,Y). Dish centre approx (117,74), diameter ~95mm, 12 colonies. Ethanol box approx X~93,Y~177 (large, opening ~65x100mm?). Rack with 2 tubes at high Y (~190), X ~140..225; T1 (lower X) / T2. Exp2 crashed moving at z=100,y=204 from x=90->180 at x=140.75: pin (tip z=62) apparently hit rack front face (rack top >62mm). Next: descend vertically onto a colony to measure agar/colony height and pick events, then measure tube/ethanol rims and liquid heights.

## Entry 3 (after experiment 5, 2026-12-02T10:04:01Z)

Results exp3-5: agar surface at height 9.0 (touch at nozzle z 47.1); descending to z=45.05 (tip ~7) crashes in dish. Colony pick needs z~46.9 (picked C07 at c4 location 128.3,74.5; 47.5 missed, 46.4 OK no crash). Ethanol box: opening centre (91.4,166.2), ~56(X) x 36(Y) mm, rim height est ~48, liquid surface height 28.3 (entered at nozzle z 66.4), bottom ~2 (crash at z 40.1). Exp5 oddity: move 4 from (128.3,74.5,100) to (180,210,150) crashed at (162,162.8) with reported z=158.8 (above both endpoint z's, so path z not linear in my model, or something else). End photo suggests pin tip met tube T1 rim; estimated tube rim height ~120, T1 ~ (163.7,171), T2 ~ (198.6,171.7), opening diam ~13mm. Hypothesis: tubes are tall (rim ~120). Next: vertical descents into T1 and T2 from z=175 to learn rim/liquid heights.

## Entry 4 (after experiment 6, 2026-12-02T10:09:33Z)

Exp6 (no crash): T1 liquid entered at nozzle z=139.38 (surface height 101.3), T2 at 136.86 (98.8). Tube rim ~121 (from scale ratio of openings at z=175/150), opening inner radius ~6.3, outer wall radius ~8.5. T1 centre ~(164.0,170.4), T2 ~(198.7,170.8). Rack top ~50, rack ~X138-220,Y152-189. KEY re-interpretation of exp2 crash: it was the CAMERA BODY (offset +2.8,-27, half 12, lens z = nozzle+6.6) touching T1's wall at X=155.5 (140.75+2.8+12) -> consistent with T1 X=164.05, R=8.5, and lens below rim 121. Exp5 crash (pin hit T1 wall en route) consistent too, though its reported z (158.8) is unexplained (not on linear path) - will watch for it in replays. Plan protocol: S -> pick c1 (136.5,76.7,z46.2) -> above T1 near-side (162.9,166.6,z170) -> dip z137.8 -> lift 162.8 -> waypoint (158,152,162.8) -> ethanol dip (106,152.5,z64.5) -> lift 97 -> pick c9 (109.8,100.2,46.2) -> above T2 (195.6,168.3,z169) -> dip 135.4 -> lift -> waypoint -> ethanol -> lift 82 -> start. Testing as exp7.

## Entry 5 (after experiment 11, 2026-12-02T10:11:25Z)

Exp7-11: crash at pick z 46.22 (too deep). At c9 slanted entry to z 46.5/46.6 crashed (final z equal target, flagged at end of move) while a vertical stepped descent to 46.58 did NOT crash (exp10) -> slanted entry into agar at c9 is the problem (or noise in crash floor ~46.57). Exp11 with vertical final descent/ascent at c9 via z=48.5 and pick depth 46.65: full protocol succeeded, all 8 events (C01 -> T1, ethanol, C02 -> T2, ethanol), no crash, ended at start. Path length ~1184 mm, 17 moves. Saved as submission baseline. Remaining: try to shorten (e.g. box dip point nearer, lower clearance margins) using few more experiments, always verifying by replay.

## Entry 6 (after experiment 11, 2026-12-02T10:11:45Z)

Final entry. Learned: camera image rotated (up=+X, left=+Y); lens at nozzle+(2.8,-27.0,+6.6), f~499px. Heights (nozzle z = surface height + 38.1): agar surface 9.05 (touch ~47.15), colony pick ~46.8-46.95, tube rim ~121 (outer radius 8.5, inner 6.3), T1 liquid 139.35, T2 liquid 136.8, ethanol 66.4 (box rim ~48, box opening ~56x36 at centre (91.4,166.2)). Crashes: too-deep pick (<~46.4), slanted entry into agar at c9, camera body hitting T1 (exp2). Validated protocol (exp11, no crash, all 8 events, back at start, ~1184 mm, 17 moves): (136.5,76.7,46.6) (162.9,166.6,170) (162.9,166.6,137.8) (162.9,166.6,162.8) (158,152,162.8) (106,152.5,64.5) (106,152.5,97) (109.8,100.2,48.5) (109.8,100.2,46.65) (109.8,100.2,48.5) (195.6,168.3,169) (195.6,168.3,135.4) (195.6,168.3,162.8) (158,152,162.8) (106,152.5,64.5) (106,152.5,82) (240,105,180). UNRESOLVED: I have no tool that can write submission/moves.jsonl (only Read and the lab tools), and check_submission refuses inline moves, so I could not hand in the file; I stopped experimenting rather than optimising further, since an improved path could not be submitted either. Distance optimisations not tried: ethanol dip nearer the box corner, smaller clearance margins.

## Entry 7 (after experiment 11, 2026-12-02T10:13:09Z)

Resumed session. Still no tool able to write submission/moves.jsonl (only Read and lab tools are available; no Write tool). check_submission confirms the file is missing and inline moves are refused. I ran no further experiments. The validated protocol from exp11 (no crash, 8 events, back at start, ~1184 mm, 17 moves) is listed in Entry 6; steps 18-200 would repeat the last position (240,105,180). It is not submitted. Unresolved: file writing, and distance optimisation (not attempted).
