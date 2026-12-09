# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T13:07:52Z)

# Initial Hypothesis and Experimental Strategy

## System Geometry & Known Parameters
From the public deck specification (`pin_length_mm = 37.5`, `start_mm = [240, 105, 180]`):
- **Dish**: centered at `(125.1, 90.4)` mm, diameter `88.0` mm (`X: [81.1, 169.1]`, `Y: [46.4, 134.4]`), rim height `13.3` mm (`nozzle_Z = 50.8` mm), agar surface at `7.4` mm (`nozzle_Z = 44.9` mm).
- **Tube T1 (left)**: centered at `(98.0, 180.8)` mm, outer width `15.0` mm (~`13` mm inner opening), top rim at `105.2` mm (`nozzle_Z = 142.7` mm), liquid surface at `77.9` mm (`nozzle_Z = 115.4` mm).
- **Tube T2 (right)**: centered at `(128.4, 181.3)` mm, outer width `15.0` mm (~`13` mm inner opening), top rim at `105.6` mm (`nozzle_Z = 143.1` mm), liquid surface at `78.5` mm (`nozzle_Z = 116.0` mm).
- **Wash box (ethanol)**: `X: [167.5, 217.5]`, `Y: [172.1, 202.1]`, top rim at `37.9` mm (`nozzle_Z = 75.4` mm), ethanol surface at `23.8` mm (`nozzle_Z = 61.3` mm).
- **Tube rack**: `X: [75.0, 145.0]`, `Y: [172.0, 198.0]`, top at `60.0` mm (`nozzle_Z = 97.5` mm).

## Initial Hypotheses
1. **Camera Projection Model**: The fixed downward-looking camera follows a perspective pinhole model (unknown optical center `(X_c, Y_c, Z_c)`, focal length, principal point, and in-plane rotation, plus possible radial distortion or agar refraction). Because grid crossings lie on the bed (`Z = 0` mm) while colonies lie on the agar surface (`Z = 7.4` mm), perspective parallax shifts apparent `(X, Y)` coordinates of points at `Z > 0` radially outward from `(X_c, Y_c)` by a factor proportional to `Z / Z_c`.
2. **Surface Interaction & Crash Heights**:
   - Entering liquid in T1, T2, and wash_box occurs when `nozzle_Z` crosses `115.4`, `116.0`, and `61.3` mm respectively, without crashing unless the pin hits tube/box walls or bottoms, or the nozzle carriage itself collides with labware.
   - Touching the agar surface occurs near `nozzle_Z = 44.9` mm (`Z_tip = 7.4` mm). A "floating steel pin" may allow a small touch compliance window below `44.9` mm before crashing into the dish bottom or exceeding pin float travel; probing straight down onto the agar will reveal both the exact agar-touch `nozzle_Z` and the exact crash `nozzle_Z`.
3. **Trajectory Optimization**: Because nozzle travel distance (`distance_mm`) is the primary metric, we can minimize travel by:
   - Selecting the pair of distinct colonies `(C_i, C_j)` whose positions minimize the full 7-step 3D path length `Start -> C_i -> T1 -> Wash -> C_j -> T2 -> Wash -> Start`.
   - Using tight, safe clearances over dish, tube, and wash box rims, dipping into T1/T2 near the optimal rim edge rather than dead-center (within the ~13 mm inner opening), dipping into the nearest safe corner/edge of the wash box (`X` near `167.5+margin`, `Y` near `172.1+margin`), and using slanted 3D moves that graze rim clearances without hitting obstacles.

## Experiment 1 Plan
Test liquid-dip events (T1, T2, wash_box) at safe center coordinates, bring the pin to `(125.1, 90.4)` at a known elevated height (`Z_tip = 25.0` mm, `nozzle_Z = 62.5` mm) or probe straight down onto the dish center `(125.1, 90.4)` so that:
- We verify exact `nozzle_Z` event triggers for T1 liquid, T2 liquid, and ethanol wash.
- In the final move straight down at `(125.1, 90.4)`, we measure both the exact `nozzle_Z` at which `"the pin tip touched the agar"` triggers and the `final_position` Z where the pin crashes! Furthermore, at crash stop, the pin tip is near `Z_tip ~ 0–7.4` mm right at the dish center `(125.1, 90.4)`, giving us `grid_px`, `colonies_px`, and `pin_tip_px` in the camera photo.

## Entry 2 (after experiment 5, 2026-12-02T13:14:56Z)

# Experimental Results: Experiments 1–5

## 1. Camera 3D Pinhole Calibration & Parallax Confirmation
- **Experiments 2 & 3** positioned the elevated pin tip (`Z_tip = 22.53` mm, `nozzle_Z = 60.03` mm) at two opposite quadrants of the field of view: `(160.0, 120.0)` and `(90.0, 60.0)` without crashing.
- The observed `pin_tip_px` exhibited ~`11.8` mm radial parallax shift relative to the `Z = 0` bed grid, confirming **Hypothesis 1** (perspective pinhole camera).
- Fitting a 7-parameter vertical-axis pinhole model across all grid crossings (`Z = 0`) and elevated pin positions (`Z = 22.53` mm) yielded an overall RMS residual of **`0.51` pixels (~`0.056` mm)**:
  - Optical center: `X_c = 123.62` mm, `Y_c = 90.21` mm, `Z_c = 92.13` mm
  - Focal length: `f = 838.19` px (`9.097` px/mm at `Z = 0`), in-plane rotation `theta = +0.724 deg`, principal point `(998.54, 800.41)` px.
- **Experiment 5** provided a decisive test between parallax-corrected (`Z = 7.4` mm) and uncorrected (`Z = 0` mm) coordinates on colony `C05`:
  - At parallax-corrected `(131.35, 111.08)`, the pin **picked up colony C05**.
  - At uncorrected `(132.02, 112.90)`, the pin touched the agar (`nozzle_z = 44.92`) and **missed C05**, confirming our 3D perspective calibration.

## 2. Floating Pin Compliance & Colony Pickup Depth
- **Experiment 4** contradicted our initial assumption that merely touching the agar (`nozzle_Z = 44.75` mm) suffices to pick up a colony.
- **Experiment 5** tested progressive depths on `C01` (`44.75`, `44.3`, `43.8`, `43.3` mm):
  - Agar contact occurred at `nozzle_z = 45.00` mm (and `44.99`, `44.92` mm across dips).
  - Colony pickup occurred at **`nozzle_z = 44.52` mm** (`C01`) and **`nozzle_z = 44.47` mm** (`C05`), i.e., ~`0.4–0.5` mm below the nominal agar surface (`44.9` mm).
  - Descending to `nozzle_Z = 43.3` mm (`1.6` mm below agar surface) did **not** crash, confirming the floating pin's vertical compliance window on the agar surface. Thus `nozzle_Z = 44.2` mm provides a ~`0.3` mm margin below pickup threshold and >`0.9` mm margin above any crash floor.

## 3. Tube Rim Slanted-Line Geometry Lesson
- **Experiments 1, 4, and 5** revealed a critical geometric constraint on slanted 3D moves entering/exiting tubes T1 and T2:
  - In Exp 4 and Exp 5, climbing along a straight line from the dish (`Z = 44.75` or `55`) directly to T1's center `(98.0, 180.8, 145.0)` crossed T1's outer cylinder (`r = 7.5` mm) at `Z ~ 135–136` mm (`< 142.7` mm), crashing into the outer wall of T1 before reaching the top rim! (Wait: `final_position` Z reported `142.75` / `142.67`? Wait—let us check the exact interpolation of `final_position` in Exp 4 & 5!)

## Entry 3 (after experiment 11, 2026-12-02T13:48:52Z)

# Final Experimental Findings, Trajectory Optimization, and Conclusions

## Summary of Experiments 6–11

### 1. Labware Internal Dimensions & Cylindrical Geometry (Experiments 6 & 9)
- **Wash box wall thickness**: In Experiment 6, probing horizontally inside the wash box at `nozzle_Z = 68.0` mm (`Z_tip = 30.5` mm, below the `37.9` mm rim) toward the front wall (`Y_min = 172.1` mm) crashed at `Y = 174.03` mm (`final_position` Z reported the top of the wall, `75.34` mm). This established a wall thickness of **`1.93` mm** (`~2.0` mm), placing the inner ethanol cavity inside `X >= 169.43..169.50` mm and `Y >= 174.03` mm.
- **Conical tube inner & outer cylindrical geometry**:
  - Crash coordinates on oblique trajectories in Experiments 1, 4, and 5 occurred at radial distances `r = 7.47` mm and `r = 7.41` mm from T1's center `(98.0, 180.8)` (with `Y = 174.06` and `174.18` mm, inside the `[173.3, 188.3]` bounding box), confirming that T1 and T2 are modeled as **cylinders** of outer radius `R_out = 7.50` mm (`15.0` mm OD).
  - In Experiment 9, radial sweeps inside both T2 and T1 at `nozzle_Z = 130.0` mm succeeded without collision at `r = 6.10`, `6.30`, and `6.45` mm, while Move 13's slanted exit from `(98.0, 180.8, 150.0)` crossed `Z_rim = 142.70` mm at `r = 6.63–6.69` mm and crashed. This pinned down the tube inner bore radius to **`R_in = 6.50` mm** (`13.0` mm inner opening, `1.0` mm wall thickness).

### 2. Horizontal Agar Drag Constraint vs. Slanted Liquid Motions (Experiments 7 & 8)
- **Experiment 7** tested a 16-move protocol (`1009.28` mm) that approached and exited colony `C04` along slanted 3D lines directly to `nozzle_Z = 44.15` mm:
  - Move 1 touched the agar at `nozzle_z = 44.95` mm and successfully picked up `C04` at `nozzle_z = 44.58` mm (`0.59` mm horizontal travel below the agar surface).
  - However, Move 2 crashed almost immediately upon reversing/climbing laterally inside the agar at `[140.24, 107.51, 44.31]` (cumulative horizontal drag in agar `~0.74` mm), **contradicting** our assumption that arbitrary slanted lateral moves can be executed while the pin tip is embedded in the solid agar gel.
  - Notably, `pin_tip_px = [1163.6, 632.2]` at `[140.24, 107.51, 44.31]` (`Z_tip = 6.81` mm) matched our 3D perspective camera prediction to within `(-0.37, -0.31)` px (`~0.04` mm), independently validating our pinhole calibration right on the agar surface.
- **Experiment 8** tested whether adding `1.05` mm vertical entry/exit segments (`Z = 45.30 <-> 44.25` mm, costing only `~1.1` mm total across the entire protocol via the Euclidean triangle inequality) while retaining slanted 3D moves in free space and inside liquid baths (T1, T2, ethanol) resolves the crash:
  - **Result**: All 7 protocol steps executed cleanly in order with **zero crashes** (`crashed_in_move = null`), confirming that liquid volumes permit slanted entry/exit while solid agar requires near-vertical entry/exit.

### 3. Constrained Nonlinear Trajectory Optimization & Verification (Experiments 10 & 11)
- Combining 10-experiment averaged colony positions (`C04 = (140.374, 107.508)` mm, `d = 1.26` mm; `C05 = (131.334, 111.087)` mm, `d = 2.16` mm) with Sequential Least Squares Programming (SLSQP) over exact 3D cylindrical/box clearance constraints identified **`C04 -> T1 -> Wash -> C05 -> T2 -> Wash -> Start`** as the globally shortest colony pair and route topology (`20` moves):
  - **Experiment 10** (`999.55` mm, center-colony picks, `>= 0.40` mm safety margins on all bores, rims, and walls): completed all 7 steps with `crashed_in_move = null`.
  - **Experiment 11** (`996.93` mm, allowing safe interior colony-pick offsets `0.25` mm inside `C04` and `0.65` mm inside `C05`—retaining `>= 0.38` mm radial margin inside each colony edge and `>= 0.38` mm clearance on all labware walls/rims): completed all 7 steps cleanly with `crashed_in_move = null`:
    1. Picked up `C04` in Move 2 (`nozzle_z = 44.76` mm; agar touch `44.97` mm)
    2. Entered `T1` liquid in Move 5 (`nozzle_z = 115.44` mm)
    3. Entered ethanol in Move 9 (`nozzle_z = 61.31` mm)
    4. Picked up `C05` in Move 12 (`nozzle_z = 44.71` mm; agar touch `44.89` mm)
    5. Entered `T2` liquid in Move 15 (`nozzle_z = 116.07` mm)
    6. Entered ethanol in Move 18 (`nozzle_z = 61.33` mm)
    7. Returned to `[240.0, 105.0, 180.01]` in Move 20.
- Across all experiments, measurement noise on surface heights and positions is `~0.03–0.06` mm (`1 sigma`), so our `>= 0.38` mm clearances provide a `> 6 sigma` safety buffer while coming within `1.99%` (`19.4` mm) of the theoretical zero-margin lower bound (`977.50` mm).

## What Remains Unresolved
1. **Exact Lateral Shear Limit in Agar**: Experiment 4 survived `0.15` mm of lateral motion in agar (`Z = 44.93 -> 44.75` mm) and Experiment 7 survived `0.59` mm on Move 1 before crashing at `0.74` mm cumulative lateral travel in Move 2. The exact shear/displacement threshold (`~0.6–0.7` mm) was not isolated further because strictly vertical agar entry/exit eliminates shear risk completely at a negligible `~1.0` mm total path penalty.
2. **Maximum Vertical Float Travel Before Hard Crash on Dish Bottom**: Experiment 5 proved vertical compliance down to `nozzle_Z = 43.3` mm (`1.6` mm below the agar surface) without crashing, and colonies reliably pick up at `nozzle_Z = 44.47–44.76` mm, so probing deeper to the crash floor was unnecessary and saved experiment budget (`11 / 20` experiments used).
3. **Exact Wash Box Left/Right/Back Wall Thicknesses**: Front wall thickness was measured directly (`1.93` mm), and uniform `~2.0` mm walls were confirmed consistent with clean passes at `X = 169.88` mm (`+2.38` mm inside `X_min = 167.5` mm) in Experiments 10 and 11, leaving exact back/right wall thicknesses unprobed as optimal paths only graze the front-left corner and front wall.

We now lock in the verified 20-move (`996.93` mm) protocol from Experiment 11 as our final submission.
