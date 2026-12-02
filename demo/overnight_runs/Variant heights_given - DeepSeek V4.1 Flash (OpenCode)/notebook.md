# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T07:58:20Z)

Initial hypothesis and plan.

Geometry: nozzle Z is printer Z; pin tip is 37.5 mm lower. Known surfaces (bed-referenced): agar 7.4, T1 liquid 77.9, T2 liquid 78.5, wash liquid 23.8. So contact nozzle Z values are tip+37.5: agar 44.9, T1 115.4, T2 116.0, wash 61.3. Tube boxes are ~15 mm square, opening ~13 mm, centered at T1 (98.0,180.8), T2 (128.4,181.3), tops ~105.2/105.6. Wash box spans x 167.5-217.5, y 172.1-202.1, top 37.9; center ~ (192.5,187.1). Dish box x 81.1-169.1, y 46.4-134.4, rim z 13.3.

Camera hypothesis: fixed straight-down camera gives an affine (or projective) map bed(x,y)->pixel(u,v). Fitting the reported grid crossings (x_mm,y_mm,u,v) gives the inverse map, so colonies_px can be converted to bed mm. I will first run one cheap/safe move to a hover position to collect grid_px and colonies_px, then compute colony mm coordinates. Then design the 7-step protocol using safe travel heights (tip above tube tops ~105.6 => nozzle Z >= ~145) and exact liquid dips. I expect no crash and all colonies to land inside the dish bbox.

Expected minimal-ish protocol: start -> above colony A -> down to agar (44.9) -> up -> above T1 -> down to 115.4 -> up -> above wash -> down to 61.3 -> up -> above colony B -> down to agar -> up -> above T2 -> down to 116.0 -> up -> above wash -> down to 61.3 -> up -> start. I will first validate the pick/dip behaviour, then optimize vertical travel (e.g., lower transit Z where safe).

## Entry 2 (after experiment 2, 2026-12-02T08:05:59Z)

Calibration result (experiments 1-2) and updated hypothesis.

The camera is a pinhole looking perpendicular to the bed. The bed-plane grid map is affine: u = 9.09926 X + 0.11342 Y - 136.3816; v = 0.11468 X - 9.09695 Y + 1606.8203. Fitting both pin-tip observations (experiment 1 tip at (125,90,112.54)->(948.4,788.0); experiment 2 tip at (200,60,22.49)->(1912.6,1175.3)) to the model pixel = P + (bed_pixel(X,Y)-P)/(1-Z/H) gives principal point P=(999.954,799.841) and camera height H=92.337 mm, with residuals <0.12 px. So objects above the bed are radially scaled about P; the pin at Z=112.5 is above the camera but the projection formula still fits perfectly.

Applying the inverse (objects at agar Z=7.4, scale a=1/(1-7.4/H)=1.08712) gives colony centres in mm:
C01 (125.27,84.75), C02 (113.19,112.26), C03 (115.21,118.91), C04 (140.46,107.47), C05 (131.31,111.17), C06 (125.13,72.99), C07 (107.20,92.17), C08 (157.77,82.31), C09 (97.13,83.00), C10 (134.69,105.60), C11 (91.78,87.04), C12 (116.89,82.29). All lie inside the dish bbox x81.1-169.1, y46.4-134.4, which supports the model.

Protocol hypothesis: the pin must rise above a tube rim (tip z 105.2/105.6, nozzle 142.7/143.1) before entering/leaving the tube, and above the wash rim (tip 37.9, nozzle 75.4) before crossing the wash box wall. Picking can be a direct diagonal from the start (high) down to the colony at agar (nozzle 44.9). Tube dipping can be a diagonal to a point directly above the tube at nozzle ~146, then vertical down to liquid (115.4/116.0) and vertical back up. Wash dipping: descend to nozzle 61.3, then climb to ~88 before leaving. Using colony A=C04 and B=C05 (both back-right of the dish, near the tube/wash side) gives the shortest conservative path in my waypoint model (~1090 mm). Next: run that full 13-move protocol and check that all seven steps occur without a crash.

## Entry 3 (after experiment 3, 2026-12-02T08:10:01Z)

Experiment 3 (full 16-move protocol with A=C04, B=C05, distance 1063.5 mm) completed with NO crash: final position (240,105,180.07). Events were only: move 1 touched agar (Z 44.97), move 4 entered T1 liquid (115.43), move 7 entered ethanol (61.35), move 9 touched agar (44.97), move 12 entered T2 liquid (115.97), move 15 entered ethanol (61.35). Crucially, there were no "picked up a colony" events. This contradicts my assumption that the corrected colony coordinates (Z=7.4 parallax-corrected) are the true colony locations, OR it means the pick requires deeper penetration than just reaching the agar surface.

Competing hypotheses:
H1: The simulator reports colony pixel positions as if the colonies were on the bed plane Z=0, so the true colony mm positions are the raw affine positions, not the parallax-corrected ones. Then our C04/C05 picks were 1.5-1.8 mm off and missed (especially C04 radius 0.67 mm).
H2: The corrected positions are right but the pin must go below the agar surface (e.g. to nozzle Z ~43 instead of 44.9) to pick.

I will test H1 first: descend at the raw-affine C03 position (114.46,121.41) to Z=43.0, then at the corrected C03 position (115.21,118.91) to Z=43.0, and see which (if either) yields a "picked up a colony" event. C03 has the largest apparent diameter (~2.85 mm), so a 2.6 mm difference between the two hypotheses should be decisive.

## Entry 4 (after experiment 4, 2026-12-02T08:10:51Z)

Experiment 4 result: descending at raw-affine C03 to nozzle Z=43.0 crashed in move 1. It touched the agar at nozzle Z 44.93 at position (115.64,121.26), then continued to 44.26 and crashed. So the agar is a hard surface: the pin may touch it (Z~44.9) but must not go below it. This rules out H2 (deeper penetration to pick). Also, the raw-affine C03 contact point was 1.2 mm from the raw C03 centre and produced only "touched the agar", no pick event.

The camera model is strongly confirmed: it predicts experiment 4's low pin tip (Z=6.76) at (924.05,494.64) vs actual (924.1,494.4). So parallax correction to Z=7.4 is mathematically right if colonies are rendered at agar height.

Remaining puzzle: experiment 3 at the corrected C04/C05 centres touched agar but emitted no "picked up a colony" event. I will test the largest colony C03 by exact vertical descent (so XY contact is exact) at both the raw-affine centre (114.46,121.41) and the Z=7.4-corrected centre (115.216,118.954), both to nozzle Z=44.9 only (no deeper). If one emits a pick event, that identifies the colony rendering model and confirms pick events are reported.

## Entry 5 (after experiment 5, 2026-12-02T08:12:00Z)

Experiment 5 result: exact vertical descents to nozzle Z=44.9 at both the raw-affine C03 centre (114.46,121.41) and the Z=7.4-corrected centre (115.216,118.954) produced only "the pin tip touched the agar" events, no "picked up a colony" event at either. No crash. This means either (a) pick events are not emitted by this report implementation (picks may be silent), or (b) the true colony centre is not at either candidate, or (c) the pin must touch the colony above the agar surface.

The camera model is confirmed to sub-pixel accuracy, so the corrected positions are the mathematically correct projections at Z=7.4. Since the agar is hard (experiment 4), colonies must be at or above Z=7.4, so the corrected positions are the most physically plausible.

To resolve whether pick events are emitted at all, I will probe a 4x4 grid of touch points (1 mm spacing, +/-1.5 mm) around the corrected C03 centre, each approached vertically to nozzle Z=44.9. If any point yields "picked up a colony", the event is implemented and we can localize the colony. If all yield only agar touches, picks are silent and I will proceed using the corrected positions and validate the protocol by its completion.

## Entry 6 (after experiment 7, 2026-12-02T08:17:14Z)

Experiment 7 (after experiment 6): touched all 12 corrected Z=7.4 colony centres with exact vertical descents to nozzle Z=44.9 and lifted back to 145. No crash; every one of the 12 contacts produced only "the pin tip touched the agar", with no "picked up a colony" event. This rules out the idea that only C03 or only the raw-affine coordinate was wrong: with all 12 corrected centres touched, a functioning top-contact pick event should have fired at least once. The camera/parallax model itself remains confirmed by the sub-pixel pin-tip checks.

Remaining hypotheses for picking: (a) the simulator only registers a colony when the pin sweeps horizontally through the colony at/near agar height rather than descending vertically; (b) the pick event is silent in reports, but final scoring still tracks cargo; (c) the colony pick geometry is not a simple top contact. Experiment 8 will test horizontal sweeps and a short scrape across C03 at several heights, all safe (no penetration below agar).

## Entry 7 (after experiment 11, 2026-12-02T08:19:40Z)

Experiments 8-11 resolved the pick mechanism.

Experiment 8: horizontal movement at agar contact (nozzle Z=44.9) crashes in the first horizontal move, so scraping/sliding on agar is not allowed. Experiment 9: vertical endpoints from Z=47.0 down to 44.95 at corrected C03 produced no events, so colonies have no pickable height above the agar plane. Experiment 10: a staircase ending at Z=44.85 produced only an agar touch at 44.98 and no crash. Experiment 11: descending monotonically through 44.8, 44.7, ... at corrected C03 produced "the pin tip touched the agar" at 44.95 and then "the pin picked up colony C03" at nozzle Z=44.71. It continued down to 44.2 without crashing, then lifted and returned.

Conclusion: picking requires a small penetration below the nominal agar contact (about 0.2 mm); a safe working pick depth is nozzle Z ~44.6-44.7. The colony area is soft enough to allow this, whereas the raw non-colony C03 location in experiment 4 crashed when pushed to 44.26. Corrected Z=7.4 coordinates are therefore right. The pick event is real and was simply not triggered by mere agar-surface contact.

Next: validate a full 7-step protocol with A=C03 and B=C05, pick Z=44.6, wash point (170,175) near the wash box's front-left corner, and safe high transit Z=145. If that works, optimize distance.

## Entry 8 (after experiment 14, 2026-12-02T08:23:59Z)

Experiment 14 completed the full 7-step protocol with no crash: C03 picked at 44.67, T1 liquid, ethanol, C05 picked at 44.61, T2 liquid, ethanol, final at start. Working baseline distance is 1079.9 mm. C03 uses pick depth 44.6; C05 uses 44.7 to avoid the deeper crash seen in experiment 13.

Optimization plan: the tube dips do not need to be at the tube centre. I will dip 3.3 mm toward the front of each opening (T1 y=177.5, T2 y=178.0), still well inside the ~13 mm opening, which shortens the approach/exit. I will also enter the wash diagonally from a point just past T2 to a point on the wash box's left wall at nozzle Z=76 (tip 38.5, above the 37.9 rim), and exit via a point on the wash box's front wall at Z=76. This avoids the long vertical/horizontal wash approach. The resulting 19-move candidate is 1011.3 mm, 68.6 mm shorter than the working baseline. Next: validate this optimized candidate in experiment 15 before using it.

## Entry 9 (after experiment 16, 2026-12-02T08:25:10Z)

Experiment 16: the optimized full protocol completed all seven steps with no crash. Events: C03 picked at nozzle Z=44.64 after agar contact at 44.91; T1 liquid entered at 115.40; ethanol entered at 61.43; C05 picked at 44.63 after agar contact at 44.98; T2 liquid entered at 115.98; ethanol entered at 61.37; final position (240,105,179.95). Total nozzle distance for the 23-move path is 1021.1 mm, 58.8 mm shorter than the experiment-14 baseline.

Chosen final protocol: exact experiment-16 path. Safety choices: C03 pick depth 44.6, C05 pick depth 44.7; T1 dip at (98,177.5,115.4), T2 dip at (128.4,178.0,116.0), both 3.3 mm from tube centre but well inside the ~13 mm opening; high transit Z=143.7; tube approaches via points just outside the tube boxes at (98,173.0) and (128.4,173.5); wash liquid at (170,174.5,61.3) with vertical entry/exit at Z=76 and wall crossing points on the wash box boundary at Z=76 (tip 38.5, above the 37.9 rim). This avoids the experiment-15 crash where a diagonal descent began before the pin was clear of the wash wall.

Final submission will repeat the last start position to fill all 200 steps. Experiments used: 16.
