# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T15:12:07Z)

Initial theory: Deck has an agar dish with colonies, two tubes in a rack at back (high Y), ethanol box beside. Start (240,105,180). Plan: exp1 = high-altitude photo(s) (z~180) at a couple of XY positions to locate dish/tubes/box from grid lines; camera offset from nozzle unknown, calibrate using grid crossings. Then touch-down experiments (vertical moves) to measure agar, colony pick window, tube liquid depth, ethanol depth. Then assemble protocol with safety margins; combine measurements in few experiments by chaining many moves. Unknown: camera offset/rotation, heights.

## Entry 2 (after experiment 5, 2026-12-02T15:20:42Z)

Results so far (exp1-5). Camera model works: camera at nozzle+(-2.2,-24, +10.4 above nozzle), f~453px, image u=-y, v=-x; pin tip always at pixel (75,271). Agar contact at nozzle z 32.75-32.81 (stable across 3 colonies: no visible tilt on nominal deck); colony pick event ~0.25 below contact (32.5); vertical descent to 30.82 (2.0 below contact) CRASHED (exp2) -> pick window ~[0.25,<2.0] below contact; picks at 1.0-1.1 below contact worked 4 times (C10,C04,C11,C12). Ethanol surface nozzle z 50.56-50.64 (box rim est tip 46.6). T1 liquid 126.4-126.5, T2 liquid 121.08; tube rims est tip ~127 (parallax), travelled at nozzle 153.5-156 over them without crash. Tubes at T1 (156.8,169.5), T2 (195.3,169) confirmed by dip events; ethanol box interior X66-122,Y154-190. Exp5 full replay: picks d(128.5,104)=C11 and f(118.7,99.4)=C12 worked, T1 dip and ethanol dip worked; CRASHED in move 13 = diagonal exit from the agar pick (tip 0.26 below surface while moving laterally ~0.6mm) -> lateral motion below agar surface is a crash; must lift vertically to above the agar before moving sideways. Theory revised: add vertical lift to hover z 34.2 after each pick. T2 dip and the return still untested. Next: exp6 = corrected full protocol.

## Entry 3 (after experiment 7, 2026-12-02T15:21:58Z)

Pre-submission robustness check (stop by stop; rig errors: position 0.1, pin 0.2, agar tilt 0.5, tube 0.3 -> worst-case vertical sum 0.8 at picks, 0.3 at dips/rims).
Exp6 and exp7 (final candidate, identical to submission steps 1-23) replayed with no crash and all 8 events (C11 pick, T1 liquid, ethanol, C12 pick, T2 liquid, ethanol) and return to start.
- Pick 1 (128.5,104.0): contact nozzle z 32.73-32.81, pick onset ~0.25-0.4 below contact, crash seen at 2.0 below contact (exp2). Pick z 31.68 = ~1.1 below contact -> worst case 0.3..1.9 below: inside window [~0.4 observed onset .. <2.0], thin margin on the deep side but the crash depth is only bounded by 1.99. Hover 34.2 is 1.4 above contact > 0.8 error, so no lateral motion under the surface; exits are vertical.
- Pick 2 (118.7,99.4): same z, same reasoning; different colony (C12 vs C11).
- T1 dip z 124.9: liquid surface 126.41-126.49 -> 1.5 deep; minus 0.3 errors still >1.2 in the liquid. Pin XY 0.7 mm from my estimate of the centre, opening radius ~6.6 mm, tube shift 0.3 -> fine.
- T2 dip z 119.5: surface 121.08-121.15 -> 1.6 deep, same.
- Ethanol dips z 49.2: surface 50.55-50.65 -> 1.4 deep; box interior is ~5 mm from the pin in X and ~7 in Y.
- Sideways moves over tube rims at nozzle 154 (tip 130.9), parallax rim estimate tip ~127 (+-2), and exp4 travelled at tip 132.9 and exp6/7 at 130.4/130.9 without crash -> margin >=~3 vs 0.3 error. Box rim crossings keep tip >=~50 vs rim ~46.6. Route past T1 on the front side keeps >=4 mm from its wall.
Unresolved: exact crash depth in agar (only bounded 1.1..2.0), exact rim heights (only bounded by non-crash), and the true tilt effect on copies (not testable). Learned: camera model, the dish/colony/tube/box positions and heights, lateral motion in agar crashes. 2 experiments' budget of 10 used 9 credits.
