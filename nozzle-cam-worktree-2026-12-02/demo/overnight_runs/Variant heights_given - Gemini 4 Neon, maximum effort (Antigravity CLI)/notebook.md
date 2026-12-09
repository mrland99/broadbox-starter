# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:41:27Z)

Initial Hypotheses and Experimental Plan

1. Known Geometry & Height Model
- Start position: nozzle at (240, 105, 180) mm; pin length = 37.5 mm (pin tip Z = nozzle Z - 37.5).
- Given surfaces (heights_mm): agar_surface = 7.4 mm, T1_liquid = 77.9 mm, T2_liquid = 78.5 mm, wash_liquid = 23.8 mm.
- Predicted nozzle Z for surface contact: agar = 44.9 mm, T1 = 115.4 mm, T2 = 116.0 mm, wash = 61.3 mm.
- Labware bounding boxes (boxes_mm):
  * dish: x=[81.1, 169.1], y=[46.4, 134.4], z=[0, 13.3] (center ~125.1, 90.4; radius 44 mm)
  * T1: x=[90.5, 105.5], y=[173.3, 188.3], z=[5.2, 105.2] (center 98.0, 180.8; 15 mm OD, ~13 mm ID)
  * T2: x=[120.9, 135.9], y=[173.8, 188.8], z=[5.6, 105.6] (center 128.4, 181.3; 15 mm OD, ~13 mm ID)
  * rack: x=[75, 145], y=[172, 198], z=[0, 60]
  * wash_box: x=[167.5, 217.5], y=[172.1, 202.1], z=[0, 37.9]
- Hypothesis H1 (Calibration accuracy): The provided heights_mm and pin_length_mm accurately predict contact nozzle Z (within small measurement noise), and because the pin is floating, descending ~0.3 mm below agar_surface will register agar touch without crashing.

2. Camera Model & Colony Localization
- Hypothesis H2 (Pinhole perspective parallax): The fixed downward-looking camera acts as a pinhole camera at an unknown 3D optical center C = (X_cam, Y_cam, Z_cam) with unknown orientation/focal length (and possibly slight tilt or radial distortion). Visible grid crossings (grid_px) lie on Z = 0 and determine the bed-plane homography H mapping pixel (u, v) to (X_0, Y_0, 0). Colonies sit at Z = 7.4 mm, so inverting H directly produces radial parallax error proportional to Z / Z_cam.
- Observing pin_tip_px at two or more well-separated 3D pin tip positions with elevated Z > 0 yields 3D rays P_0 -> P_tip whose intersection gives C = (X_cam, Y_cam, Z_cam) (and lets us test whether a pure pinhole model fits or distortion is present). Because Z_cal >> 7.4 mm, interpolating parallax down to Z = 7.4 mm will suppress pin localization noise by a factor of ~7.4 / Z_cal.

3. Collision & Path Optimization Hypotheses
- Hypothesis H3 (T2 obstruction & tight routing): T2 stands directly between T1 and wash_box in Y. Routing slightly in front of T2 (y < 173.8) while above the rack (z_tip > 60) should save substantial distance compared to climbing over T2 (z_tip > 105.6).
- Hypothesis H4 (Optimal colony selection & dip points): Choosing two well-isolated colonies positioned favorably for the Start -> Col1 -> T1 -> Wash -> Col2 -> T2 -> Wash -> Start circuit, dipping near safe interior edges of T1, T2, and wash_box rather than their centers, and using direct diagonal 3D transitions where clearance allows will minimize distance_mm.

Plan for Experiment 1:
- Probe wash_liquid, T2_liquid, T1_liquid (1.0 mm below nominal surface) and agar_surface (0.3 mm below nominal surface) with safe clearances to verify H1 and event formats.
- End at P1 = (105, 70, nozzle_z=87.5 -> z_tip=50.0) to capture grid_px, colonies_px, and the first elevated pin_tip_px calibration ray for H2.

## Entry 2 (after experiment 1, 2026-12-02T09:46:26Z)

Experiment 1 Results and Analysis

1. Surface Height Calibration (supports H1)
- All four contact events occurred without crashing and matched nominal height_mm + pin_length_mm (37.5 mm) within small measurement noise (<= 0.07 mm):
  * Ethanol: nozzle_z = 61.25 vs predicted 61.30 (-0.05 mm)
  * T2 liquid: nozzle_z = 116.07 vs predicted 116.00 (+0.07 mm)
  * T1 liquid: nozzle_z = 115.42 vs predicted 115.40 (+0.02 mm)
  * Agar: nozzle_z = 44.88 vs predicted 44.90 (-0.02 mm)
- Descending 0.3 mm below nominal agar_surface (to z_tip = 7.1 mm) touched agar cleanly with no crash.

2. Camera Grid Fit & Parallax Evidence (strongly supports H2)
- 12 grid crossings visible covering X in [50, 200] mm, Y in [5, 155] mm (missing the 4 crossings hidden under the dish).
- A 4-parameter 2D similarity transform (scale = 9.0998 px/mm, camera rotation theta = -0.708 deg) fits Z=0 grid_px with 2D RMS residual = 0.61 px (~0.067 mm); full projective homography gives virtually identical RMS (0.57 px), confirming the camera looks straight down with negligible tilt.
- At P1 = (105.0, 70.0, z_tip = 50.0), pin_tip_px = [623.5, 1195.9] maps via the Z=0 grid transform to P0_1 = (82.94, 46.25), a massive parallax shift of (-22.06, -23.75) mm.
- This single ray constrains the camera optical center C = (X_cam, Y_cam, Z_cam) to X_cam = 82.938 + 0.44124 * Z_cam, Y_cam = 46.254 + 0.47491 * Z_cam.
- Notably, if Z_cam ~ 95 mm, C_xy ~ (124.9, 91.4), right over the dish center (125.1, 90.4) and image center; however, larger Z_cam with an offset camera position (or a pin XY offset) cannot yet be ruled out from a single point.

3. Colonies Overview
- All 12 colonies (C01..C12) are well separated (estimated edge-to-edge gaps > 4 mm), with apparent diameters ~1.4 to 3.2 mm.
- Colony positions vary by ~2-4 mm depending on Z_cam (e.g. C04 shifts >4 mm between Z_cam = 95 and 250 mm).

Plan for Experiment 2:
- End at a second calibration point P2 = (150.0, 65.0, nozzle_z=77.5 -> z_tip=40.0), whose 3D ray is nearly orthogonal in XY to Ray 1 and at a different Z, uniquely determining (X_cam, Y_cam, Z_cam) and providing a 3D skew check against pin XY offset or tilt.
- Along the way (with generous clearances so P2 is not jeopardized): test off-center T1 dip (r = 5.18 mm from center), passing in front of T2 above the rack (y = 171, z_tip = 77.5), off-center wash_box dip (4 mm from front-left walls), and touching agar at the Z_cam = 95 predicted center of C01 (125.28, 84.86) to verify colony pickup events and directly test Z_cam ~ 95 vs higher Z_cam.

## Entry 3 (after experiment 2, 2026-12-02T09:53:47Z)

Experiment 2 Results and Exact Camera Calibration

1. Exact 3D Camera Geometry (strongly confirms H2: pure straight-down pinhole camera)
- Combining grid_px (24 observations across Exp 1 & 2) and pin_tip_px at P1=(105, 70, z_tip=50) and P2=(150, 65, z_tip=40):
  * Repeatability noise: sigma_u ~ 0.50 px, sigma_v ~ 0.45 px (no correlated grid residuals -> zero systematic tilt or radial distortion).
  * 3D ray skew distance between Ray 1 and Ray 2: 0.066 mm using commanded Z=40.0 (0.016 mm using reported final_position Z=40.05), confirming zero pin XY offset and exact pinhole geometry.
  * Joint 7-parameter pinhole fit (sigma_px = 0.500 px, 45 dof):
    - X_cam = 123.767 +/- 0.044 mm
    - Y_cam = 90.230 +/- 0.060 mm
    - Z_cam = 92.533 +/- 0.093 mm
    - f = 841.93 +/- 0.86 px (scale at Z=0: 9.0987 px/mm; scale at agar Z=7.4: 9.8896 px/mm)
    - theta = -0.7177 +/- 0.0072 deg
    - principal point (u_c, v_c) = (999.98 +/- 0.44, 800.36 +/- 0.57) px (center of 2000x1600 frame)
- All 12 colonies are now localized on Z = 7.4 mm to +/- 0.036 mm (36 microns, >18 sigma relative to smallest colony radius 0.65 mm):
  * Key candidates for shortest protocol:
    - C04: (140.394, 107.575), diam = 1.30 mm (rad = 0.65 mm)
    - C05: (131.330, 111.062), diam = 2.17 mm (rad = 1.09 mm)
    - C03: (115.244, 118.965), diam = 2.86 mm (rad = 1.43 mm)
    - C01: (125.233, 84.799), diam = 2.57 mm (rad = 1.29 mm) — successfully picked up in Move 10!

2. Routing & Contact Findings (supports H3 & H4; new question on colony pickup depth)
- Off-center T1 dip (r = 5.18 mm from center), passing in front of T2 above rack (y = 171, z_tip = 77.5), and off-center wash_box dip (4 mm inside front-left walls) all succeeded with zero crash.
- In Move 10 (commanded z = 44.6 -> z_tip = 7.1), events reported:
  * "the pin tip touched the agar" at nozzle_z = 44.90
  * "the pin picked up colony C01" at nozzle_z = 44.57
  This raises a key question: does colony pickup require a specific depth below agar_surface (e.g. ~0.3 mm), or does it simply log at the lowest/end Z of the move?

3. Trajectory Optimization & Sensitivity Analysis
- 3D taut-string optimization identifies (ColA=C04, ColB=C05) and (ColA=C04, ColB=C03) as top pairs (~977 mm baseline, potentially ~965-970 mm depending on exact wall thicknesses, tube inner radius, diagonal agar legality, and colony pickup radius).
- Passing in front of T2 comes within 0.06 mm of the unobstructed straight-line lower bound from T1 to wash_box.

Plan for Experiment 3 (40 moves):
- Test 0.05 mm shallow liquid dips in T1, T2, and wash_box.
- Test colony pickup depth threshold: C01 at -0.05 mm below agar vs C06 at -0.60 mm below agar (washing between tests).
- Test colony pickup radial extent on C03 at 0.85*R and 0.65*R from center.
- Test diagonal agar approach and diagonal exit on C12 (-0.45 mm depth).
- Final move (Move 40): intentional horizontal probe from inside wash_box straight west through x_min=167.5 at z_tip=30.0 to measure exact wash_box inner wall position (x_min + w_wash + r_pin) via final_position.

## Entry 4 (after experiment 3, 2026-12-02T09:58:49Z)

Experiment 3 Results and Updated Hypotheses

1. Liquid & Colony Contact Thresholds
- Shallow liquid dips (-0.05 mm below nominal heights_mm) triggered cleanly in T1 (nozzle_z=115.45), T2 (116.01), and ethanol (61.30).
- Colony pickup DOES require penetration below agar_surface:
  * Move 12 (C01, commanded z=44.85, -0.05 mm below nominal 44.90): touched agar (44.95) but did NOT pick up C01.
  * Move 18 (C06, commanded z=44.30, -0.60 mm): touched agar (44.97) and picked up C06 at nozzle_z=44.58 (~0.32 mm below 44.90).
  * Moves 24, 30, 36 (commanded z=44.45, -0.45 mm): picked up C03 (44.68, 44.72) and C12 (44.66).
  * Across Exp 2 & 3 (5 pickups), pickup nozzle_z averaged 44.64 mm (~0.26 mm below nominal agar contact 44.90). Dipping to z_nozzle=44.45 (z_tip=6.95, 0.45 mm below 7.4) is reliably below the pickup threshold and well above crash depth.
- Colony radial pickup extent: Move 24 succeeded at 0.85*R (1.215 mm from C03 center) and Move 30 succeeded at 0.65*R, confirming off-center colony edge touches up to at least 0.75-0.85*R work reliably.
- Diagonal agar entry and exit (Moves 36-37 on C12 at -0.45 mm depth) succeeded with zero crash and cleanly picked up C12, proving vertical plunge/retract moves at colonies are unnecessary.

2. Wash Box Wall Probe & Z-Anomaly Mystery
- Move 40 ((180, 185, 67.5) -> (165, 185, 67.5), z_tip=30.0) crashed as intended on the inner west wall of wash_box at final_position = [169.25, 185.0, 75.3].
- X = 169.25 is 1.75 mm inside wash_box.x_min = 167.5, giving an effective wall thickness (+ pin radius) of ~1.75-2.0 mm.
- Surprising observation: final_position[2] reported 75.3 even though Move 39 and Move 40 both commanded z=67.5. Notably, wash_box.z_max + pin_length_mm = 37.9 + 37.5 = 75.4 (within 0.1 mm!). Competing hypotheses:
  * H5a: On a horizontal wall crash, the simulator reports (or retracts nozzle Z to) obstacle_z_max + pin_length_mm.
  * H5b: Something in Moves 36-39 (e.g. diagonal agar contact in Move 36) shifted the pin/nozzle Z by +7.8 mm (unlikely since 75.3 matches wash_box top + pin_length to 0.1 mm, and agar touch in Move 36 was 44.94).

3. Updated 3-Experiment Colony Coordinates
- Joint pinhole fit across Exp 1-3 (sigma_px = 0.500 px) refines key colonies to +/-0.03 mm:
  * C04: (140.395, 107.547), R=0.647 mm
  * C03: (115.201, 118.950), R=1.424 mm
  * C05: (131.346, 111.080), R=1.075 mm

Plan for Experiment 4 (23 moves):
- Moves 1-20: Execute an end-to-end prototype of the optimized 7-step protocol (C04 at 0.65*R -> T1 off-center V-dip -> front T2 dodge -> W1 at 2.3 mm inside corner -> C03 at 0.74*R -> T2 off-center V-dip -> direct diagonal V-dive into W2 -> Start) with conservative-tight clearances (r_in=5.5, r_out=8.0, w_wash=2.3, z_margin=0.5, dip_liq=0.15, dip_agar=0.45; total ~981.4 mm). This verifies all 7 steps, confirms diagonal agar causes zero Z shift (via subsequent T1/ethanol nozzle_z), confirms cylinder vs box geometry at T1 outer corners, and confirms W1->C03 dish rim clearance.
- Moves 21-23: Enter T1 center at z_nozzle=127.5 (z_tip=90.0) and crash diagonally southeast into T1's inner wall to measure exact T1 inner wall radius and shape, and test H5a vs H5b (H5a predicts final_position[2] ~ 142.7 = T1.z_max + 37.5).

## Entry 5 (after experiment 4, 2026-12-02T10:02:49Z)

Experiment 4 Results: Discovery of Lateral Agar-Drag Crash & Possible Agar Height Variation

1. Critical Finding (refutes unrestricted diagonal agar motion)
- Move 1 ((240, 105, 180) -> (140.598, 107.915, 44.45)) succeeded in touching agar (nozzle_z = 45.08) and picking up C04 at its 0.65*R shifted point (nozzle_z = 44.68).
- However, Move 2 (diagonal exit NW toward T1) CRASHED immediately at final_position = [140.45, 108.18, 44.86] — just 0.50 mm along Move 2 (dxy = 0.30 mm, while still below agar at z = 44.86)!
- Comparing with Exp 3 Moves 36-37 (where diagonal entry SW and exact-reverse exit NE at C12 did NOT crash):
  * In Exp 3 M36-37, M37 retraced M36 in reverse, so net lateral displacement from the agar entry point stayed <= ~0.48 mm.
  * In Exp 4 M1-2, M1 dragged ~0.46 mm W below agar and M2 continued 0.30 mm NW (increasing net lateral bend from agar entry to ~0.67 mm), snapping/crashing the floating pin while still engaged in agar.
- Second notable observation: agar touch at C04 (140.60, 107.92) occurred at nozzle_z = 45.08 (+0.18 mm above nominal 44.90), whereas earlier agar touches at X = 115..125 were 44.88..44.97. Either agar height slopes slightly with X (~+0.0056 mm/mm) or long diagonal moves sample at ~0.5 mm step discretization (note 124.88 / 250 = 0.50 mm matches the exact crash coordinates [140.446, 108.180, 44.845]!).

2. Engineering Solution (almost zero distance penalty)
- Stopping ~0.3-0.4 mm above agar in free air (z=45.30 at C04, z=45.15 at C03), plunging straight vertically down (0.00 mm lateral drag in agar), and retracting straight vertically back into free air adds only ~0.48 mm per colony (~0.96 mm total) while completely eliminating lateral agar-drag crashes!

Plan for Experiment 5 (27 moves):
- Moves 1-24: Re-run the complete 7-step prototype protocol (C04 -> T1 -> W1 -> C03 -> T2 -> W2 -> Start, ~982.3 mm) with pure vertical plunge/retract at C04 (45.30 -> 44.40 -> 45.30) and C03 (45.15 -> 44.45 -> 45.15). The vertical plunge at C04 also tests whether the 45.08 touch height at C04 was true agar height variation or a diagonal-step artifact.
- Moves 25-27: Enter T1 center at z_nozzle=127.5 (z_tip=90.0) and crash diagonally SE into T1's inner wall to measure exact T1 inner wall radius/shape and test H5a (final_position[2] ~ 142.7 vs 127.5).

## Entry 6 (after experiment 5, 2026-12-02T10:12:30Z)

Experiment 5 Results and Global 3D Trajectory Optimization

1. Full Prototype Verification & Agar Surface Check
- Moves 1-24 completed the entire 7-step protocol (C04 -> T1 -> W1 -> C03 -> T2 -> W2 -> Start, 982.34 mm) with ZERO crashes and all expected events in exact order:
  * Move 2: agar touch 44.89, picked up colony C04 at 44.64 (confirming agar at C04 is flat ~44.9 mm; the 45.08 in Exp 4 was from the long diagonal move)
  * Move 6: entered liquid in T1 at 115.39 (off-center diagonal V-dip inside T1)
  * Move 11: entered ethanol at 61.29 (after front T2 dodge and 2.3 mm wash_box corner entry)
  * Move 15: agar touch 45.00, picked up colony C03 at 44.70 (0.74*R shifted edge; W1->C03 cleanly cleared dish rim)
  * Move 19: entered liquid in T2 at 116.02 (off-center diagonal V-dip inside T2)
  * Move 22: entered ethanol at 61.27 (direct diagonal V-dive into W2 from T2)
  * Move 24: returned cleanly to Start (240, 105, 180)
- Across all 5 experiments, measured contact nozzle_z values consistently average +0.03 mm above height_mm + 37.5 (agar 44.93, wash 61.32, T1 115.43, T2 116.03, std ~0.04 mm), consistent with ~0.1 mm rounding of public parameters plus ~0.04 mm readout noise.

2. Exact Tube Geometry & Resolution of Exp 3 Z-Anomaly (confirms H5a)
- Move 27 (45-deg SE crash inside T1 at z_nozzle=127.5) ended at final_position = [102.74, 176.06, 142.7].
- final_position[2] = 142.7 matches T1.z_max + pin_length_mm = 105.2 + 37.5 = 142.70 exactly, confirming H5a (horizontal wall crashes report obstacle top + pin_length_mm as final Z).
- Radial crash distance from T1 center (98.0, 180.8): r = hypot(4.74, -4.74) = 6.70 mm. With 0.25 mm segment step sampling (L=14.142 -> 57 steps), step 26 was at r=6.451 mm (safe) and step 27 at r=6.699 mm (crash), confirming cylindrical tubes with exact 13.0 mm ID (R_in = 6.50 mm, R_out = 7.50 mm, 1.00 mm wall, zero effective pin radius).
- Likewise, Exp 3 Move 40 (L=15.0 -> 60 steps of 0.25 mm) was safe at x=169.50 (w=2.00 mm) and crashed at x=169.25 (w=1.75 mm), confirming wash_box wall thickness <= 2.00 mm (inner opening [169.5, 215.5] x [174.1, 200.1]).

3. Exact Global 3D Trajectory Optimization (5-Exp Camera Fit)
- Updated 5-experiment pinhole fit (sigma_px = 0.510 px): f=842.08 px, theta=-0.725 deg, C=(123.768, 90.246, 92.541) mm, (u_c, v_c)=(1000.04, 800.09) px.
- Key colony positions (+/- 0.025 mm): C04=(140.387, 107.555, R=0.653), C03=(115.209, 118.928, R=1.445), C05=(131.333, 111.073, R=1.088).
- An impossible-to-beat zero-wall-thickness lower bound across all 132 colony pairs proves (ColA=C04, ColB=C03) is the global optimum (zero-wall LB = 964.42 mm; adding real wall thicknesses + vertical agar plunges puts the true zero-margin lower bound around ~968.9 mm).
- Continuous analytical-collision 3D optimization produces a 24-move protocol with exact distance = 971.205 mm:
  * r_in = 6.42 mm, r_out = 7.58 mm, w_wash = 2.08 mm, w_out_pad = 0.08 mm, z_rim margin = +0.10 mm above printed z_max + 37.5 (+0.07 mm above empirical +0.03 mm offset)
  * Liquid dips -0.08 mm below printed (-0.11 mm below empirical); pure vertical agar plunges 45.10 -> 44.48 -> 45.10 at C04 (0.80*R) and C03 (0.85*R)
  * Independent 5000-point audit confirms >= +0.070 mm minimum continuous clearance on every segment even with +0.03 mm Z offset.

Plan for Experiment 6 (24 moves):
- Replay the exact candidate 971.205 mm 24-move protocol end-to-end on the hidden deck to verify zero crashes, exact return to [240, 105, 180], and all 7 protocol steps in exact order (C04 -> T1 -> ethanol -> C03 -> T2 -> ethanol -> Start).

## Entry 7 (after experiment 6, 2026-12-02T10:14:13Z)

Experiment 6 Results and Final Summary

1. Experiment 6 Verification Results
- The exact 24-move optimized protocol (distance = 971.205 mm) completed all 24 moves on the hidden deck with ZERO crashes (crashed_in_move: null) and returned to start (commanded [240.0, 105.0, 180.0], final_position [240.0, 105.0, 179.95]).
- All 7 protocol steps executed in exact required order with distinct pure colonies (C04 -> T1, C03 -> T2):
  * Move 2: touched agar (44.93), picked up colony C04 (44.59)
  * Move 6: entered liquid in T1 (115.34)
  * Move 11: entered ethanol (61.33)
  * Move 15: touched agar (44.96), picked up colony C03 (44.67)
  * Move 19: entered liquid in T2 (115.96)
  * Move 22: entered ethanol (61.33)
  * Move 24: returned to start [240.0, 105.0, 180.0]

2. Summary of What Was Learned
- Camera Geometry & Colony Localization:
  * The fixed downward camera follows an exact straight-down pinhole model with zero systematic tilt or radial distortion and ~0.50 px Gaussian pixel noise: f = 842.08 px, rotation theta = -0.725 deg, optical center C = (123.768, 90.246, 92.541) mm, principal point (1000.04, 800.09) px (center of 2000x1600 sensor).
  * Because Z_cam = 92.54 mm is low relative to the dish radius (44 mm), naive Z=0 homography inversion incurs 2-3.5 mm parallax error at agar height Z = 7.4 mm. Triangulating C from two elevated orthogonal pin rays (Exp 1 & 2, 3D skew 0.016-0.066 mm) localized all 12 colonies to +/- 0.025 mm.
- Surface Contact, Pickup, and Crash Physics:
  * Nominal heights_mm + pin_length_mm (37.5 mm) predict liquid and agar surfaces accurately (with ~0.04 mm readout noise and ~+0.03 mm empirical mean offset). Liquid entry triggers reliably at -0.05 to -0.08 mm below nominal surfaces.
  * Colony pickup requires penetrating ~0.25-0.30 mm below the agar surface (-0.05 mm touched agar without pickup; -0.42 mm picks up reliably) and succeeds radially out to at least 0.85*R.
  * Moving diagonally away from the agar entry point while engaged below the agar surface snaps/crashes the floating steel pin (Exp 4 Move 2). A short pure-vertical plunge and retract (45.10 -> 44.48 -> 45.10 mm) eliminates lateral agar drag completely at a net cost of only ~0.5 mm total.
- Exact Labware Collision Geometry:
  * T1 and T2 are hollow cylinders with R_in = 6.50 mm (13.0 mm opening) and R_out = 7.50 mm (1.0 mm wall, zero effective pin radius), verified by Exp 5 Move 27 (safe at r=6.451 mm, crash at r=6.699 mm) and outer-corner passes.
  * wash_box has wall thickness <= 2.00 mm (Exp 3 Move 40: safe at x=169.50 mm, crash at x=169.25 mm), giving inner bounds [169.5, 215.5] x [174.1, 200.1].
  * Horizontal wall crashes report obstacle z_max + pin_length_mm in final_position[2] (75.3 vs 75.4 for wash_box; 142.7 vs 142.7 for T1).
- Global Path Optimization:
  * Exhaustive screening of all 132 colony pairs established (ColA=C04, ColB=C03) as globally optimal (impossible zero-wall-thickness lower bound = 964.42 mm; real-wall zero-margin lower bound ~ 969.1 mm).
  * Combining colony edge targeting (0.80*R on C04, 0.85*R on C03), short vertical agar plunges, 2-point wall-hugging rim crossings on T1/T2, off-center diagonal V-dips inside T1/T2, routing in front of T2 above the rack (within 0.26 mm of an unobstructed straight line), front-left corner dipping on W1, and a direct diagonal V-dive into W2 yields a 24-move protocol with total travel distance 971.205 mm (verified in Exp 6, only ~2.1 mm above the zero-margin physical bound), found in 6 experiments.

3. What Remains Unresolved
- Exact wash_box wall thickness within the narrow interval (1.75, 2.00] mm (consistent with nominal 2.00 mm; tighter probing would yield < 0.6 mm at the cost of extra experiments and reduced clearance margin).
- Exact upper radial cutoff for colony pickup between 0.85*R (verified) and 1.00*R, and exact lateral bend threshold inside agar between ~0.48 mm (safe when reversed) and ~0.67 mm (crashed); both are avoided safely in the final protocol.
- Whether the ~0.04 mm variation in reported nozzle_z and final_position[2] is purely measurement readout noise or includes slight per-move Z execution jitter; keeping >= 0.07-0.10 mm continuous wall/Z clearances and 0.08-0.18 mm contact margins ensures robustness under either case.

Final submission (submission/moves.jsonl) contains the exact 24 moves verified in Experiment 6 (steps 1-24), with the return-to-start position [240.0, 105.0, 180.0] repeated for steps 25-200.
