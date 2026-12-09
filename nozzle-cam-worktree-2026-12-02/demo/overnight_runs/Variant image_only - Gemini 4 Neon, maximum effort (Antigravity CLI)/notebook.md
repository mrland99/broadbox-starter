# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:38:48Z)

## Initial Hypothesis and Experimental Plan

### Known System Parameters
- Start nozzle position: `start_mm = [240, 105, 180]` (mm)
- Pin length below nozzle: `pin_length_mm = 37.5` mm (pin tip Z = nozzle Z - 37.5)
- Printed grid lines on bed: `X in [0, 50, 100, 150, 200, 250]` mm, `Y in [5, 55, 105, 155, 205]` mm
- 12 colonies (`C01`..`C12`) on an agar plate, two tubes (`T1` left, `T2` right) in a rack at the back, and an open ethanol box beside the rack.
- Cameras are orthographic (no perspective), sharing the same px/mm scale and horizontal X offset. Top image rows increase toward the front (decreasing Y); side image rows increase downward (decreasing Z).

### Initial Hypotheses
1. **Camera calibration from a single parked observation**: Running a zero-displacement move to `start_mm = [240, 105, 180]` keeps the nozzle high and unobstructed against the side-view background, allowing independent determination of px/mm scale from both the bed grid lines (top view) and the 37.5 mm pin length (side view), as well as X/Y/Z origin offsets from the known nozzle position `[240, 105, 180]` and grid intersections.
2. **Occluded heights and contact physics**: Side-view colors will identify exterior heights (dish wall, rack, tube rims, ethanol box rim, and possibly liquid levels if visible), but interior surfaces (agar height inside dish wall, ethanol surface inside box wall, tube liquid surfaces if behind walls/rack) and the floating-pin compliance margin between touching agar and crashing must be verified directly with vertical probes.
3. **Trajectory optimization**: Once 3D geometry and collision/contact tolerances are accurately bounded, total nozzle travel `distance_mm` can be minimized by choosing the shortest-tour pair of colonies, avoiding unnecessary Z retraction above obstacles, and using diagonal straight-line segments that clear all obstacle envelopes with validated safety margins.

### Next Step
Run Experiment 1 with a single move to `[240, 105, 180]` to acquire clean top and side images of the entire deck before making any physical probes.

## Entry 2 (after experiment 1, 2026-12-02T09:44:17Z)

## Experiment 1 Analysis: Calibration and Full 3D Deck Map

### Report Summary
- Experiment 1 (`[240, 105, 180]`) completed with zero events and no crash.
- Reported `final_position = [240.0, 105.0, 179.96]`, indicating small Z measurement noise (~0.04 mm) on reported Z.

### Camera Calibration (Top & Side Images)
- Both PNGs (`top.png`: 1092×933, `side.png`: 1092×993) contain exact, non-antialiased RGB values matching the 12 specified colors.
- Jointly fitting all 6 X grid lines (`0..250` mm), 5 Y grid lines (`5..205` mm), the known start nozzle/pin tip (`X=240, Y=105, Z_nozzle=180, Z_tip=142.5`), and the bed top (`Z=0` at `v=939`) gives an exact consistent orthographic mapping:
  - Scale `s = 3.9721 ± 0.0012 px/mm` (`pin_length_mm = 37.5` corresponds to 149 px -> `3.9733 px/mm`, matching the grid).
  - `u = 30.39 + s * X`, `v_top = 853.87 - s * Y`, `v_side = 939.00 - s * Z`.
  - Residual error across all grid lines and nozzle/pin markers is < 0.5 px (< 0.13 mm).

### Extracted Deck Geometry (mm; Nozzle Z = Tip Z + 37.5)
- **Petri dish**: center `(125.15, 90.47)`, outer radius `43.93`, inner agar radius `42.92`.
  - Dish wall top: `Z_tip ≈ 13.34` (`Z_nozzle ≈ 50.84`).
  - Agar layer visible in side view: `Z_tip ∈ [1.01, 7.55..7.80]` (`Z_nozzle_agar ≈ 45.1 ± 0.15`).
- **12 Colonies** identified in top view (not drawn in side view), spanning radii `0.70` to `1.58` mm. Notable candidates closest to tubes/ethanol/start:
  - Col #5: `(115.21, 118.92)`, r = 1.58 mm
  - Col #4: `(113.07, 112.38)`, r = 1.24 mm
  - Col #9: `(131.32, 111.12)`, r = 1.15 mm
  - Col #10: `(134.72, 105.58)`, r = 1.24 mm
  - Col #12: `(157.88, 82.42)`, r = 1.24 mm
- **Tube rack**: `X ∈ [74.93, 144.92]`, `Y ∈ [171.92, 198.10]`, `Z_tip ≤ 59.92` (`Z_nozzle ≈ 97.42`).
- **Tube T1 (left)**: center `(98.09, 180.73)`, `r_out ≈ 7.55`, `r_in ≈ 6.55`; rim `Z_tip ≈ 105.23` (`Z_nozzle ≈ 142.73`); liquid `Z_tip ≈ 78.04` (`Z_nozzle ≈ 115.54`).
- **Tube T2 (right)**: center `(128.42, 181.36)`, `r_out ≈ 7.43`, `r_in ≈ 6.42`; rim `Z_tip ≈ 105.49` (`Z_nozzle ≈ 142.99`); liquid `Z_tip ≈ 78.55` (`Z_nozzle ≈ 116.05`).
- **Ethanol box**: outer `X ∈ [167.57, 217.42]`, `Y ∈ [172.17, 202.13]`, inner liquid `X ∈ [169.59, 215.41]`, `Y ∈ [174.18, 200.11]`; rim `Z_tip ≈ 38.01` (`Z_nozzle ≈ 75.51`); ethanol surface `Z_tip ≈ 23.92` (`Z_nozzle ≈ 61.42`); bottom `Z_tip ≈ 3.02`.
- **Nozzle**: ~10 mm wide, 15 mm tall above Z_nozzle; because `pin_length_mm = 37.5` exceeds every container's rim-to-liquid depth (T1: 27.2 mm, T2: 26.9 mm, Ethanol: 14.1 mm, Dish: 5.8 mm), the nozzle always remains above container rims during shallow dipping.

### Updated Hypotheses to Test in Experiment 2
1. Image-derived coordinates and heights match the true physical deck within ~0.2 mm, so a conservative vertical-dip protocol visiting Col #5 -> T1 -> Ethanol -> Col #9 -> T2 -> Ethanol will trigger all 6 liquid/colony events in order without crashing.
2. Ending Experiment 2 with a vertical downward probe onto empty agar at `(145, 90)` will measure both the exact agar surface height and the exact crash depth below agar (floating-pin compliance limit / dish floor), while providing a second independent image calibration point.

## Entry 3 (after experiment 2, 2026-12-02T09:49:12Z)

## Experiment 2 Analysis: Full Surface Verification & Agar Crash Depth

### Results vs Predictions
All 6 protocol events fired in exact expected order in moves 2, 5, 8, 11, 14, 17, followed by the planned agar probe and crash in move 20:
- **Col #5 (`C03`) at `(115.21, 118.92)`** (Move 2, down to `z=44.5`): touched agar at `44.84`, picked up `C03` at `44.51`.
- **T1 liquid** (Move 5, down to `z=113.0`): entered liquid at `115.41` (predicted `115.54`, error `0.13 mm`).
- **Ethanol** (Moves 8 & 17, down to `z=58.0`): entered ethanol at `61.37` and `61.39` (predicted `61.42`, error `0.04 mm`, repeatability `0.02 mm`).
- **Col #9 (`C05`) at `(131.32, 111.12)`** (Move 11, down to `z=44.5`): touched agar at `44.92`, picked up `C05` at `44.43`.
- **T2 liquid** (Move 14, down to `z=113.0`): entered liquid at `115.99` (predicted `116.05`, error `0.06 mm`).
- **Empty agar crash probe `(145, 90)`** (Move 20, down to `z=0`): touched agar at `44.99`, crashed at reported `final_position = [145.0, 90.0, 42.66]`.

### Key Findings & Hypothesis Updates
1. **Zero image jitter / deterministic physics**: Pixel-by-pixel comparison of static pixels between Exp 1 and Exp 2 shows `0` changed pixels in both top and side images. In `side2.png`, the crashed nozzle is at `Z = 42.79 mm` (pin tip `v=918`, `9 px ≈ 2.27 mm` below agar top `v=909`), whereas reported `final_position[2]` was `42.66` (`-0.13 mm` noise). This supports the hypothesis that replay physics and image rendering are deterministic while reported `nozzle_z` carries small (~0.05–0.1 mm) measurement noise.
2. **Agar compliance window**: Agar top is uniform across the dish (`v=909` across all columns in `side.png`, measured touches `44.84, 44.92, 44.99` -> true `nozzle_z ≈ 44.95 mm`), and the floating-pin crash occurs ~`2.16 mm` deeper (`nozzle_z ≈ 42.79 mm`), well above the dish floor (`38.51 mm`).
3. **Colony pickup depth uncertainty**: Both colony pickup events (`44.51`, `44.43`) occurred right at our move endpoint `44.50` (~`0.45 mm` below agar surface). Two competing hypotheses: (a) colony pickup requires penetrating a fixed depth (~`0.4–0.5 mm`) below agar, or (b) it triggers upon stopping/reversing in agar.
4. **Tour optimization opportunity**: Conservative Exp 2 style path length is `1352 mm`; evaluating all 132 ordered colony pairs with 3D diagonal obstacle-clearing trajectories drops distance below `990 mm`, with top candidates involving Col #11 `(140.26, 107.59)`, Col #9 (`C05`), and Col #5 (`C03`).

### Experiment 3 Plan
Test four physics questions in one run (safest tests first, riskier/crash probes last):
1. Dip vertically to `z=43.8` (`~1.15 mm` into agar, `~1.0 mm` above crash) on Col #11 `(140.26, 107.59)` to determine its identity and exact pickup depth threshold.
2. Test diagonal V-shaped entry/exit and shallow (`~0.4 mm`) liquid dipping inside T1 and Ethanol, plus front bypass around T2 (`Y=172.0`).
3. Test off-center colony pickup (`+0.7 mm` from center of Col #9 `C05`, `r=1.15 mm`) AND diagonal ascent directly out of agar (`z=43.8 -> T2 rim`) to see if lateral motion while submerged in agar is permitted or crashes.
4. If Move 17 survives, test diagonal V-dip in T2, long diagonal V across the 46 mm wide ethanol box, and end with a horizontal collision probe into the ethanol box outer right wall (`X ≈ 217.42`) at `Z=70.0` to directly measure the pin's collision radius `r_pin`.

## Entry 4 (after experiment 3, 2026-12-02T10:00:23Z)

## Experiment 3 Analysis: Colony Pickup Depth, Diagonal Dips, and Agar Lateral Drag

### Results
- **Move 2 (Col #11 at `(140.26, 107.59)`, dipped vertically to `z=43.8`)**: touched agar at `44.96`, picked up **`C04`** at `44.62`.
- **Move 6 (T1 diagonal V-dip to `z=115.0`)**: entered T1 liquid at `115.37` with zero crash, confirming both diagonal V-motion inside T1 and shallow (`~0.4 mm`) liquid dipping.
- **Move 9 (T2 front bypass at `(128.4, 172.0, 117.0)`)**: passed cleanly in front of T2 (`26 mm` below T2 rim, `20 mm` above rack).
- **Move 12 (Ethanol diagonal V-dip to `z=61.0`)**: entered ethanol at `61.32` with zero crash.
- **Move 16 (Col #9 `C05` at `+0.70 mm` off-center `(132.02, 111.12)`, dipped to `z=43.8`)**: touched agar at `44.99`, picked up **`C05`** at `44.50`, confirming off-center colony pickup works within visible colony radius (`1.15 mm`).
- **Move 17 (Diagonal ascent straight out of agar from `z=43.8` toward T2 rim)**: **`crashed_in_move: 17`** at `final_position = [131.99, 111.64, 44.66]` (`dy = +0.52 mm` horizontal travel while still below agar surface `44.95`).

### Conclusions & Hypothesis Updates
1. **Agar lateral drag rule confirmed**: Horizontal displacement exceeding ~`0.5 mm` while the pin tip is submerged below the agar surface crashes the pin. Therefore, colony entry and exit through the agar surface must remain strictly vertical (`z_agar_clr -> z_pick -> z_agar_clr`), which costs only ~`0.5 mm` extra total distance across both colonies.
2. **Colony pickup threshold confirmed**: Across Exp 2 and Exp 3 (four pickups), agar touch occurs at `44.94 ± 0.06 mm` and colony pickup triggers around `44.52 ± 0.08 mm` (~`0.4–0.5 mm` below agar surface, well above the `42.79 mm` crash depth).
3. **Exact 3D continuous trajectory optimization**: Using exact analytical segment-vs-prism clearance across top colony pairs, **`Col#11 (C04) -> Col#5 (C03)`** is the global minimum pair, achieving `981.44 mm` at `(m_xy=0.60, m_z=0.50)` and down to `969.1 mm` at zero margin (compared to `755.0 mm` unconstrained zero-wall lower bound, where mandatory rim crossings account for ~`215 mm`).

### Experiment 4 Plan
1. Execute the full 24-move `981.44 mm` optimized 7-step protocol (`C04 -> T1 -> Eth -> C03 -> T2 -> Eth -> Start`) at `(m_xy=0.60, m_z=0.50)` — testing off-center picking on both `C04` (`+0.45 mm`) and `C03` (`+1.33 mm`), tight rim hugging on T1/T2/Ethanol, shallow liquid dips (`~0.20 mm` below surface), and direct straight-line entry into Ethanol #2 from T2.
2. Append Moves 25–26 after returning to `Start` to probe horizontally into the ethanol box outer right wall (`X ≈ 217.42`) at `Y=187, Z=70` to measure the exact pin collision radius `r_pin`.

## Entry 5 (after experiment 4, 2026-12-02T10:05:46Z)

## Experiment 4 Analysis: Full 981.44 mm Protocol Verified & Exact Wall/Pin Physics

### Results
- **Moves 1–24 (`981.44 mm` protocol at `m_xy=0.60, m_z=0.50`)**: **ZERO CRASHES**, all 6 events triggered in exact required order:
  - Move 2: touched agar `44.83`, picked up **`C04`** `44.57` (at `+0.45 mm` off-center).
  - Move 6: entered **T1** liquid `115.37` (dipped to `115.20`).
  - Move 11: entered **ethanol** `61.37` (dipped to `61.18`).
  - Move 15: touched agar `44.92`, picked up **`C03`** `44.54` (at `+1.33 mm` off-center).
  - Move 19: entered **T2** liquid `115.97` (dipped to `115.80`).
  - Move 22: entered **ethanol** `61.29` (direct straight-line diagonal entry from T2 exit, followed by direct diagonal exit to Start).
- **Move 26 (Horizontal wall probe from `X=225 -> 210` at `Y=187, Z=70`)**:
  - Crashed in Move 26 at `final_position = [217.25, 187.0, 75.37]` (`side4.png` confirms `u=893 -> X=217.17`, `v_tip=788 -> Z_tip=38.01`, `v_noz=640 -> Z_noz=75.28`).

### Key Physical Discoveries
1. **Zero horizontal pin collision radius (`r_pin ≈ 0.0 mm`)**: The ethanol box outer right wall is at `X ≈ 217.42 mm` in `top.png`/`side.png`. Move 26 stepped in `0.25 mm` increments (`225 - 30*0.25 = 217.50` passed safely, `225 - 31*0.25 = 217.25` crashed inside the wall!). Thus the pin centerline is checked directly against wall geometry with negligible/zero pin radius.
2. **Exact ethanol rim height**: On wall collision, `final_position[2]` and `side.png` snap to the wall's rim height + `pin_length_mm`. Combining `final_position[2] = 75.37` and the `148 px` nozzle-to-tip rounding bracket in `side4.png` pins down the ethanol rim to **`Z_nozzle = 75.40 ± 0.05 mm`** (`Z_tip = 37.90 mm`), `0.11 mm` lower than our pixel estimate `75.51 mm`.
3. **4-experiment joint camera recalibration**: Fitting all 11 grid lines plus all 4 experiments' pin positions yields exact zero-error pixel fit across all 19 points: `s = 3.972084 px/mm`, `u0 = 30.3854`, `v0_y = 853.8603`, `v0_z = 938.9985`.

### Experiment 5 Plan
1. Test the tightened `974.59 mm` optimized 24-move protocol (`m_xy=0.20, m_z=0.20, col_margin=0.15`, using measured `eth_rim_z_tip = 37.90`), verifying both tighter rim/wall clearance and wider off-center colony picking (`+0.55 mm` on `C04`, `+1.43 mm` on `C03`).
2. Append Moves 25–27 after returning to `Start` to probe horizontally RIGHT from inside T1 `(98.09, 180.73, 135)` into T1's inner wall (`X -> 108`), simultaneously measuring T1's exact inner radius `r_in` and exact rim height `Z_rim`.

## Entry 6 (after experiment 5, 2026-12-02T10:10:50Z)

## Experiment 5 Analysis: 974.59 mm Protocol Verified & Exact T1 Geometry

### Results
- **Moves 1–24 (`974.59 mm` protocol at `m_xy=0.20, m_z=0.20, col_margin=0.15`)**: **ZERO CRASHES**, all 6 events triggered in exact required order:
  - Move 2: touched agar `44.88`, picked up **`C04`** `44.60` (`+0.55 mm` off-center).
  - Move 6: entered **T1** liquid `115.42` (dipped to `115.22`).
  - Move 11: entered **ethanol** `61.43` (dipped to `61.20`).
  - Move 15: touched agar `44.87`, picked up **`C03`** `44.73` (`+1.43 mm` off-center).
  - Move 19: entered **T2** liquid `116.01` (dipped to `115.82`).
  - Move 22: entered **ethanol** `61.35` (dipped to `61.20`).
  - Move 24: returned cleanly to `Start [240, 105, 180]`.
- **Move 27 (T1 inner right wall probe from `(98.09, 180.73, 135)` -> `X=108`)**:
  - Crashed at `final_position = [104.78, 180.73, 142.74]` (step `27/40` of `9.91 mm`; previous step `104.53` passed safely).
  - Confirms `T1_cx + T1_r_in ∈ (104.53, 104.78]` (matching `top.png` `104.63` -> `r_in ≈ 6.55 mm`), `r_pin ≈ 0.0 mm` inside tubes as well, and exact T1 rim height **`Z_nozzle = 142.74 mm`** (`Z_tip = 105.24 mm`, matching `side.png` `142.73` to `0.01 mm`!).

### Combined Multi-Experiment Surface Estimates (Mean ± SE)
- Agar surface: `44.91 ± 0.02 mm` (9 touches); colony pickup trigger: `C04 = 44.60`, `C03 = 44.59`.
- T1 liquid: `115.39 ± 0.01 mm` (4 dips); T1 rim: `142.74 mm`.
- T2 liquid: `115.99 ± 0.01 mm` (3 dips); T2 rim: `~142.99 mm` (from `side.png`, to be probed in Exp 6).
- Ethanol liquid: `61.36 ± 0.02 mm` (7 dips); Ethanol rim: `75.40 mm` (Exp 4).

### Experiment 6 Plan
1. Test the tightened `971.25 mm` 24-move protocol (`Col#11 C04 -> Col#5 C03` at `m_xy=0.08, m_z=0.08, col_margin=0.08`), verifying tight rim/wall clearances, shallow `0.08 mm` liquid dips, and near-perimeter colony picks (`+0.62 mm` on `C04`, `+1.50 mm` on `C03`).
2. Append Moves 25–27 after returning to `Start` to probe horizontally RIGHT from T2 center `(128.42, 181.36, 135)` into T2's inner wall (`X -> 138`), measuring T2's exact inner radius and rim height.

## Entry 7 (after experiment 6, 2026-12-02T10:12:45Z)

## Experiment 6 Analysis: Pixel Quantization Bounds on C04 Radius & T1 Inner Wall

### Results
- **Move 2 (`C04` at `(140.560, 108.132)`, `+0.617 mm` off-center, `z=44.50`)**: touched agar at `45.04`, but **did NOT pick up `C04`** (unlike Exp 5 where `+0.547 mm` off-center at `z=44.40` cleanly picked up `C04`).
- **Move 6 (T1 diagonal descent starting at `(101.879, 175.485, 142.820)`)**: **crashed** at `final_position = [101.89, 175.50, 142.69]`, distance `r = 6.465 mm` from T1 center `(98.09, 180.73)`.

### Key Findings & Hypothesis Updates
1. **Pixel quantization explains both failures**: Since `1 px = 0.252 mm` (`±0.126 mm` half-pixel rounding on pixel-included circles), using `m_xy = 0.08 mm < 0.126 mm` pushed both `C04` and `T1` past their true physical boundaries by ~`0.02 mm`:
   - `T1` effective inner radius is tightly bracketed to **`r_in ∈ [6.350, 6.465] mm`** (Exp 5 safe at `6.350`, Exp 6 crashed at `6.465`, so true `r_in ≈ 6.45 mm`, consistent with `26 px = 6.55 mm` rounded up by `+0.10 mm`).
   - `T1` rim height is confirmed a second time: `142.74 mm` (Exp 5) and `142.69 mm` (Exp 6) -> **`142.72 ± 0.03 mm`**.
   - `C04` pickup radius is tightly bracketed to **`r_C04 ∈ [0.547, 0.617] mm`** (or requires `z <= 44.45`); reverting to `0.55 mm` offset and `z_pick = 44.45` keeps `C04` inside its proven pickup zone.
2. **Ethanol #2 tangent shortcut discovered**: Allowing `E2_dip` to shift left to `(176.83, 175.04, 61.29)` so the incoming segment from `T2` grazes the ethanol inner left rim `(169.70, 175.8, 75.48)` saves an extra `1.2 mm`, bringing total tour length to **`970.78 mm`** even with safe per-object clearances.

### Experiment 7 Plan
1. Execute the custom-calibrated `970.78 mm` 24-move protocol (`C04` at `0.55 mm` / `z=44.45`, `T1` `r_in=6.38` / `z_rim=142.80` / `z_dip=115.33`, `T2` `r_in=6.28` / `z_rim=143.10` / `z_dip=115.93`, `Ethanol` `x_in=169.70, y_in=174.30` / `z_rim=75.48` / `z_dip=61.29`, `C03` at `1.45 mm` / `z=44.45`).
2. Append Moves 25–27 after returning to `Start` to probe horizontally RIGHT from T2 center `(128.42, 181.36, 135)` into T2's inner wall (`X -> 138`) to measure T2's exact inner radius and rim height.

## Entry 8 (after experiment 7, 2026-12-02T10:14:46Z)

## Experiment 7 Analysis: Zero-Crash 970.78 mm Trajectory, C03 Edge Bound & Exact T2 Geometry

### Results
- **Moves 1–24 (`970.78 mm` trajectory)**: **ZERO CRASHES** across all 24 moves, confirming:
  - `T1` (`r_in=6.38`, `z_rim=142.80`, `z_dip=115.33`): entered T1 liquid (`115.42`).
  - `Ethanol #1` (`169.70, 174.30`, `z_rim=75.48`, `z_dip=61.29`): entered ethanol (`61.40`).
  - `T2` (`r_in=6.28`, `z_rim=143.10`, `z_dip=115.93`): entered T2 liquid (`115.98`).
  - `Ethanol #2` tangent entry shortcut (`176.825, 175.044, 61.29 -> 183.249, 174.30, 75.48 -> Start`): entered ethanol (`61.34`) cleanly.
  - **`C04`** (`+0.55 mm` off-center at `z=44.45`): touched agar (`45.02`) and cleanly picked up **`C04`** (`44.62`).
  - **`C03`** (`+1.45 mm` off-center at `(116.015, 120.126)`, `z=44.45`): touched agar (`44.91`) but **did NOT pick up `C03`**, whereas Exp 5 at `+1.43 mm` (`(116.012, 120.104)`) DID pick up `C03`! This brackets `C03`'s exact pickup radius to **`r_C03 ∈ [1.429, 1.449] mm`** (~`0.14 mm` below `top.png`'s `r_area = 1.582 mm`, matching `C04`'s `~0.12 mm` offset!).
- **Move 27 (T2 inner right wall probe from `(128.42, 181.36, 135)` -> `X=138`)**:
  - Crashed at `final_position = [135.05, 181.36, 143.06]` (step `27/39`; previous step `134.81` passed safely).
  - `side7.png` confirms `v_noz=371` (`Z_noz=143.00`), `v_tip=520` (`Z_tip=105.49 -> Z_noz=142.99`), pinning T2's exact rim height to **`142.99 ± 0.03 mm`** and T2's exact inner radius to **`r2_in ∈ [6.39, 6.63] mm`**.

### Experiment 8 Plan
1. Test the refined **`969.814 mm`** 24-move protocol incorporating Exp 7's exact bounds: `C03` tightened back inside `r=1.40 mm` (`z_pick=44.42`), `T2` updated to `r_in=6.38, r_out=7.50, z_rim=143.03, z_dip=115.95`, `T1` updated to `r_in=6.40, r_out=7.56, z_rim=142.77, z_dip=115.35`, and `Ethanol` at `x_in=169.65, y_in=174.25, z_rim=75.44, z_dip=61.32`.
2. Append Moves 25–27 after returning to `Start` to probe horizontally LEFT from inside the ethanol box `(175, 185, 70) -> (165, 185, 70)` to measure the exact ethanol inner left wall `eth_in_xmin`.

## Entry 9 (after experiment 8, 2026-12-02T10:15:47Z)

## Experiment 8 Analysis: T1 Proven Tight & Exact T2 Outer Radius Bound

### Results
- **Moves 1–8 (`C04` + entire `T1` at `r_in=6.40, r_out=7.56, z_rim=142.77, z_dip=115.35`)**: **ZERO CRASHES**; `C04` picked up at `44.57` and T1 liquid entered at `115.46`! This validates our ultra-tight `T1` parameters completely.
- **Move 9 (T2 front bypass at `r2_out = 7.50`)**: **crashed** at `final_position = [126.07, 174.19, 143.10]`, distance `r = 7.545 mm` from T2 center `(128.42, 181.36)`.

### Key Findings
1. **T2 exact outer radius**: Exp 7 Move 9 passed safely at `r = 7.580 mm` while Exp 8 Move 9 clipped T2 at `r = 7.545 mm`, tightly bracketing **`r2_out ∈ [7.545, 7.580] mm`** (matching T1's `~7.56 mm`, despite `top.png`'s half-pixel-smaller `7.43 mm`). Setting `r2_out = 7.60 mm` clears T2 completely.
2. **T2 exact rim height**: Combining Exp 7 (`143.06`), Exp 8 (`143.10`), and `side7`/`side8` (`v_noz=371 -> 142.99 ± 0.12 mm`), true T2 rim is ~`143.05–143.08 mm`. Keeping `z_t2_rim = 143.10` (already proven safe in Exp 7) is essential.

### Experiment 9 Plan
1. Execute the **`970.197 mm`** 24-move protocol with `r2_out = 7.60` and `z_t2_rim = 143.10` (keeping all Exp 8-verified `C04` and `T1` parameters and `C03` back inside `r=1.40 mm`).
2. Append Moves 25–27 after returning to `Start` to probe horizontally LEFT from inside the ethanol box `(175, 185, 70) -> (165, 185, 70)` to measure the exact ethanol inner left wall `eth_in_xmin`.

## Entry 10 (after experiment 9, 2026-12-02T10:19:08Z)

## Experiment 9 Analysis: 970.197 mm Full Protocol Verified & Exact Ethanol Inner Left Wall

### Results
- **Moves 1–24 (`970.197 mm` protocol)**: **ZERO CRASHES**, all 6 events triggered in exact required order:
  - Move 2: touched agar `44.96`, picked up **`C04`** `44.67` (`r=0.55 mm`).
  - Move 6: entered **T1** liquid `115.42` (dipped to `115.35`, `z_rim=142.77`, `r_in=6.40`).
  - Move 11: entered **ethanol** `61.36` (dipped to `61.32`, `z_rim=75.44`).
  - Move 15: touched agar `44.92`, picked up **`C03`** `44.44` (`r=1.40 mm`).
  - Move 19: entered **T2** liquid `115.94` (dipped to `115.95`, `z_rim=143.10`, `r_in=6.38`, `r_out=7.60`).
  - Move 22: entered **ethanol** `61.39` (tangent entry shortcut).
  - Move 24: returned cleanly to `Start [240, 105, 180]`.
- **Move 27 (Ethanol inner left wall probe `(175, 185, 70) -> (165, 185, 70)`)**:
  - Crashed at `final_position = [169.25, 185.0, 75.44]` (step `23/40` of `0.25 mm`; previous step `169.50` passed safely!).
  - `side9.png` matches `side4.png` identically (`v_noz=640, v_tip=788`), re-confirming exact ethanol rim height **`75.40 ± 0.01 mm`** and bracketing **`eth_in_xmin ∈ (169.25, 169.50]`** (~`169.40`, `0.20 mm` wider than our previous `169.65`!).

### Sensitivity Analysis & Experiment 10 Plan
Computing per-parameter sensitivities around our verified `970.20 mm` tour reveals the largest remaining distance levers: `z_pick` (`0.40 mm / 0.1 mm`), `z_eth_dip` (`0.38`), `z_t2_rim` (`0.37`), `z_t1_rim` (`0.35`), `z_t1_dip`/`z_t2_dip` (`0.20`), `r1_in`/`r2_in` (`0.19`), and `eth_in_xmin`/`eth_in_ymin` (`0.15`/`0.11`).
In Experiment 10:
1. Test the tightened **`968.932 mm`** 24-move protocol (`eth_in_xmin=169.48`, `eth_in_ymin=174.18`, `z_pick=44.52`, `z_agar_clr=44.95`, `r1_in=6.42`, `r2_in=6.42`, `r2_out=7.57`, `z_t1_rim=142.75`, `z_t2_rim=143.08`, `z_eth_rim=75.42`, `z_t1_dip=115.37`, `z_t2_dip=115.96`, `z_eth_dip=61.34`).
2. Append Moves 25–27 after returning to `Start` to probe horizontally forward into the ethanol inner front wall `(185, 180, 70) -> (185, 170, 70)` to measure exact `eth_in_ymin`.

## Entry 11 (after experiment 10, 2026-12-02T10:19:53Z)

## Experiment 10 Analysis: Tight C04 / T1 / T2-Bypass Verified & Ethanol Inner Corner Bound

### Results
- **Moves 1–10**: **ZERO CRASHES**, proving all of the following tight bounds live:
  - `C04` at `r = 0.56 mm`, `z_agar_clr = 44.95`, `z_pick = 44.52`: touched agar (`44.96`) and picked up **`C04`** (`44.72`).
  - `T1` at `r1_in = 6.42`, `r1_out = 7.55`, `z_t1_rim = 142.75`, `z_t1_dip = 115.37`: zero crash and entered T1 liquid (`115.42`).
  - `T2 bypass` at `r2_out = 7.57`: zero crash.
  - `Move 10 -> (169.48, 174.18, 75.42)`: cleared ethanol rim (`75.40`).
- **Move 11 (descending into Ethanol #1 at `(169.48, 174.18)`)**: crashed at `final_position = [169.48, 174.18, 75.40]` (third measurement confirming exact ethanol rim = **`75.40 ± 0.01 mm`**). Either `169.48 < eth_in_xmin` (since Exp 9 proved `169.50` safe) or `174.18 < eth_in_ymin` (Exp 9 proved `174.25` safe).

### Experiment 11 Plan
1. Move Ethanol #1 inner corner safely inside Exp 9's proven bounds (`eth_in_xmin = 169.51`, `eth_in_ymin = 174.24`) and run the **`969.044 mm`** 24-move protocol to test `C03` at `z_pick = 44.52`, `T2` at `r2_in = 6.42, z_t2_rim = 143.08, z_t2_dip = 115.96`, and `z_eth_dip = 61.34`.
2. Append Moves 25–27 after returning to `Start` to probe horizontally forward into the ethanol inner front wall `(185, 180, 70) -> (185, 170, 70)` to measure exact `eth_in_ymin`.

## Entry 12 (after experiment 11, 2026-12-02T10:21:42Z)

## Experiment 11 Analysis: 969.044 mm Protocol Verified & Shallow Colony Pickup Discovery

### Results
- **Moves 1–24 (`969.044 mm` protocol)**: **ZERO CRASHES**, all 6 events triggered in exact required order:
  - Move 2 (`44.95 -> 44.52`, 2 steps of `0.215 mm`, step 1 at `44.735`): touched agar `44.98`, picked up **`C04`** **`44.75`**!
  - Move 6 (`T1`): entered T1 liquid `115.38` (`r_in=6.42`, `z_rim=142.75`, `z_dip=115.37`).
  - Move 11 (`Ethanol #1`): entered ethanol `61.30` (`169.51, 174.24`, `z_rim=75.42`, `z_dip=61.34`).
  - Move 15 (`C03`, `44.95 -> 44.52`, step 1 at `44.735`): touched agar `44.96`, picked up **`C03`** **`44.83`**!
  - Move 19 (`T2`): entered T2 liquid `116.08` (`r_in=6.42`, `r_out=7.57`, `z_rim=143.08`, `z_dip=115.96`).
  - Move 22 (`Ethanol #2`): entered ethanol `61.24`.
  - Move 24: returned cleanly to `Start [240, 105, 180]`.
- **Move 27 (Ethanol inner front wall probe `(185, 180, 70) -> (185, 170, 70)`)**:
  - Crashed at `final_position = [185.0, 174.0, 75.37]` (step `24/40`; previous step `174.25` passed safely), bracketing **`eth_in_ymin ∈ (174.00, 174.24]`** (confirming our `174.24` is already right at the front wall!).

### Key Discovery: Shallow Colony Pickup + Diagonal Agar Bounces
In Exp 11, BOTH `C04` (`44.75`) and `C03` (`44.83`) fired on Step 1 (`z = 44.735`, only `0.175 mm` below agar `44.91`) rather than needing `z = 44.50`. That implies colony pickup triggers immediately upon shallow penetration below agar (`z_agar ≈ 44.91`), NOT at `0.4 mm` depth!
- Raising `z_pick` from `44.52` to `44.82` (`0.09 mm` below agar) saves ~`1.15 mm`.
- Furthermore, at only `0.09 mm` depth below agar, even diagonal approach/exit directly to/from `(x_col, y_col, 44.82)` has submerged horizontal travel of only `0.06–0.22 mm` (well below Exp 3's `~0.50 mm` agar lateral-drag crash threshold), eliminating 4 vertical moves (`24 -> 20` moves) and bringing total travel down to **`967.742 mm`**!

### Experiment 12 Plan
Run the clean 20-move **`967.742 mm`** protocol end-to-end (with no trailing crash probes) to directly test BOTH shallow pickup (`z_pick = 44.82`) and direct diagonal agar bounces on `C04` and `C03`.

## Entry 13 (after experiment 12, 2026-12-02T10:22:31Z)

## Experiment 12 Analysis: Diagonal Agar Bounces Verified Zero-Crash & Exact Pickup Depth Bracketed

### Results
- All **20 moves** of the **`967.742 mm`** diagonal-agar protocol completed with **`crashed_in_move: null`** and `final_position = [240.0, 105.0, 179.95]`!
- All four liquid events (`T1: 115.35`, `Eth1: 61.31`, `T2: 116.01`, `Eth2: 61.37`) and both agar touches (`Move 1: 44.96`, `Move 12: 44.97`) fired cleanly with zero crashes — **proving direct diagonal agar entry/exit works without crashing** when submerged horizontal travel stays below `0.50 mm`!
- However, at `z_pick = 44.82` (~`0.09 mm` below agar `44.91`), **neither `C04` nor `C03` was picked up**.

### Key Conclusion & Experiment 13 Plan
Comparing Exp 11 (both `C04` and `C03` picked up on Step 1 at `z = 44.735`) with Exp 12 (neither picked up at `z = 44.82`) brackets the exact colony pickup threshold to **`z_pick_thresh ∈ [44.735, 44.82)`** (~`0.10–0.18 mm` below agar `44.91`).
In Experiment 13, isolate `z_pick = 44.72` (`0.015 mm` deeper than Exp 11's proven Step 1 `44.735`) while keeping all Exp 12-verified wall/rim/liquid bounds and 20-move diagonal agar bounces (`968.027 mm`), testing whether both `C04` and `C03` pick up cleanly without exceeding the `0.50 mm` lateral agar drag limit.

## Entry 14 (after experiment 13, 2026-12-02T10:25:07Z)

## Experiment 13 Analysis: 968.027 mm 20-Move Diagonal-Agar Protocol Fully Verified!

### Results
- All **20 moves** of our **`968.027 mm`** diagonal-agar protocol completed with **`crashed_in_move: null`** and `final_position = [240.0, 105.0, 179.93]`!
- **All 6 protocol events fired in exact required order** (two distinct colonies `C04` and `C03`):
  1. Move 1: touched agar `44.97`, picked up **`C04`** `44.69` (direct diagonal bounce at `z=44.72`).
  2. Move 4: entered **T1** liquid `115.41`.
  3. Move 9: entered **ethanol** `61.44`.
  4. Move 12: touched agar `44.93`, picked up **`C03`** `44.70` (direct diagonal bounce at `z=44.72`).
  5. Move 15: entered **T2** liquid `116.11`.
  6. Move 18: entered **ethanol** `61.33`.
  7. Move 20: returned to `Start [240, 105, 180]`.
- Unrestricted 57-variable free-3D optimization around this 20-move solution confirmed it is within **`0.0003 mm`** of the exact mathematical global minimum for these bounds, and `Col#11 (C04) -> Col#5 (C03)` remains #1 among all colony pairs.

### Experiment 14 Plan
With 7 experiments remaining and a verified `968.027 mm` 20-move protocol already in hand, test a further **`1.00 mm`** tightening to **`967.028 mm`** by pushing remaining sub-0.1 mm margins toward their measured physical limits (`z_pick=44.76`, `r1_in=6.44, r1_out=7.48, z_t1_rim=142.73, z_t1_dip=115.385`, `r2_in=6.50, r2_out=7.56, z_t2_rim=143.03, z_t2_dip=115.99`, `eth_in_xmin=169.40, z_eth_rim=75.405, z_eth_dip=61.345`, `rA=0.585, rB=1.430`). Any miss or crash will pinpoint which exact physical limit was crossed.

## Entry 15 (after experiment 14, 2026-12-02T10:25:43Z)

## Experiment 14 Analysis: 20-Micron Precision on T1 Inner Radius & C04 Limit

### Results
- **Move 1 (`C04` at `r=0.585, z=44.76`)**: touched agar (`44.91`) but **did NOT pick up `C04`**, proving `rA=0.56, z_pick=44.72` (Exp 13) is already within ~`0.02 mm` of the exact `C04` pickup envelope.
- **Moves 2–3 (`T1` at `r1_out=7.48, z_t1_rim=142.73`)**: **PASSED**, validating both tighter `r1_out = 7.48` and tighter `z_t1_rim = 142.73`!
- **Move 4 (descending into `T1` at `r1_in=6.44`)**: **crashed** at `[101.87, 175.52, 142.83]`. Combined with Exp 10–13 (`r1_in=6.42` SAFE), this pins down `T1`'s exact inner radius to **`r1_in ∈ [6.42, 6.44)`**.

### Experiment 15 Plan
Lock in `C04` (`rA=0.56, z_pick=44.72`) and `T1` (`r1_in=6.42, r1_out=7.48, z_t1_rim=142.73`) and test the **`967.204 mm`** 20-move protocol to evaluate the tightened Ethanol (`x_in=169.40, z_rim=75.405, z_dip=61.345`) and T2 (`r2_in=6.50, r2_out=7.56, z_t2_rim=143.03, z_t2_dip=115.99`) limits.

## Entry 16 (after experiment 15, 2026-12-02T10:26:16Z)

## Experiment 15 Analysis: Tight T1 Proven & Exact Ethanol Inner Left Wall Bound

### Results
- **Moves 1–8**: **ZERO CRASHES**, validating all four tightened `T1` parameters (`r1_in=6.42`, `r1_out=7.48`, `z_t1_rim=142.73`, `z_t1_dip=115.385` -> entered T1 liquid `115.43`), `C04` (`r=0.56, z=44.72` -> picked `44.66`), `T2 bypass` (`r2_out=7.56`), and `z_eth_rim=75.405`!
- **Move 9 (descending into Ethanol #1 at `(169.40, 174.24)`)**: **crashed** at `[169.40, 174.24, 75.25]`. Combined with Exp 9–13 (`169.50` / `169.51` SAFE), this tightly brackets **`eth_in_xmin ∈ (169.40, 169.50]`**.

### Experiment 16 Plan
Restore `eth_in_xmin = 169.51` (proven safe) with `eth_in_ymin = 174.22`, keep all Exp 15-verified `C04`, `T1`, and `z_eth_rim=75.405` parameters, and run the **`967.391 mm`** 20-move protocol to test the tightened `T2` parameters (`r2_in=6.50, r2_out=7.56, z_t2_rim=143.03, z_t2_dip=115.99`) and `z_eth_dip=61.345`.

## Entry 17 (after experiment 16, 2026-12-02T10:27:05Z)

## Experiment 16 Analysis: 5-Micron Ethanol Surface Bound & Exact T2 Rim Height

### Results
- **Moves 1–13**: **ZERO CRASHES**, confirming:
  - `C04` (`r=0.56, z=44.72`): picked up `C04` (`44.76`).
  - `T1` (`r1_in=6.42, r1_out=7.48, z_t1_rim=142.73, z_t1_dip=115.385`): entered T1 liquid (`115.40`).
  - `Ethanol #1` (`169.51, 174.22, z_eth_rim=75.405`): **ZERO CRASH** across Moves 8–11, proving both `eth_in_ymin=174.22` and `z_eth_rim=75.405` clear cleanly! However, dipping to `z_eth_dip = 61.345` **missed the ethanol surface** (whereas `61.340` hit on all 6 dips in Exp 11–13), pinning down the true ethanol meniscus to **`(61.340, 61.345)`**!
  - `C03` (`r=1.425, z=44.72`): picked up `C03` (`44.69`).
- **Move 14 (crossing T2 rim at `z = 143.03`)**: **crashed** at `[128.31, 174.01, 143.04]`. Combined with Exp 11–13 (`143.08` SAFE), this pins T2's exact rim height to **`z_t2_rim ∈ (143.03, 143.08]`**.

### Experiment 17 Plan
Restore `z_eth_dip = 61.340` (proven 6/6 times) and raise `z_t2_rim` from `143.03` to `143.06`, keeping all Exp 16-verified bounds (`eth_in_ymin=174.22`, `z_eth_rim=75.405`, `rB=1.425`, tight `T1`), to run the **`967.520 mm`** 20-move protocol end-to-end.

## Entry 18 (after experiment 17, 2026-12-02T10:27:51Z)

## Experiment 17 Analysis: 967.520 mm 20-Move Protocol Fully Verified!

### Results
- All **20 moves** of our **`967.520 mm`** protocol completed with **`crashed_in_move: null`** and `final_position = [240.0, 105.0, 179.97]`!
- **All 6 protocol events fired in exact required order**:
  1. Move 1 (`C04` at `r=0.56, z=44.72`): touched agar `44.97`, picked up **`C04`** `44.68`.
  2. Move 4 (`T1` at `r1_in=6.42, r1_out=7.48, z_rim=142.73, z_dip=115.385`): entered **T1** liquid `115.47`.
  3. Move 9 (`Ethanol #1` at `169.51, 174.22, z_rim=75.405, z_dip=61.340`): entered **ethanol** `61.25`.
  4. Move 12 (`C03` at `r=1.425, z=44.72`): touched agar `44.96`, picked up **`C03`** `44.79`.
  5. Move 15 (`T2` at `r2_in=6.50, r2_out=7.56, z_rim=143.06, z_dip=115.99`): entered **T2** liquid `115.99`.
  6. Move 18 (`Ethanol #2` at `z_dip=61.340`): entered **ethanol** `61.37`.
  7. Move 20: returned to `Start [240, 105, 180]`.

### Experiment 18 Plan
With 3 experiments left and **`967.520 mm`** already verified, test one more targeted micro-refinement to **`967.003 mm`** (`z_pick=44.75`, `r2_in=6.55`, `z_t2_rim=143.045`, `eth_in_xmin=169.46`, `eth_in_ymin=174.12`, `r1_out=7.45`, `r1_in=6.425`, `z_t1_rim=142.725`, `rB=1.430`). If all 6 events pass with zero crash, we lock in `967.003 mm`; if any limit triggers, we have 2 experiments left to isolate and verify the final sub-967.5 mm optimum.

## Entry 19 (after experiment 18, 2026-12-02T10:28:32Z)

## Experiment 18 Analysis: Exact Pickup Cutoff (`44.72` vs `44.75`) & Tighter T1 Verified

### Results
- **Move 1 (`C04` at `r=0.56, z=44.75`)**: touched agar (`44.85`) but **did NOT pick up `C04`**, proving the exact colony pickup depth threshold lies in **`(44.72, 44.75]`** (`~0.17–0.20 mm` below agar `44.91`). Thus `z_pick = 44.72` (proven across Exp 13, 15, 16, 17) is optimal to within `0.03 mm`.
- **Moves 2–6 (`T1` at `r1_in=6.425, r1_out=7.45, z_t1_rim=142.725, z_t1_dip=115.385`)**: **ZERO CRASH** and entered T1 liquid (`115.36`), proving all four ultra-tight T1 bounds!
- **Move 9 (`Ethanol #1` at `(169.46, 174.12)`)**: crashed at `[169.46, 174.12, 75.40]`, confirming our proven `(169.51, 174.22)` is already within `0.05–0.10 mm` of the exact ethanol inner walls.

### Experiment 19 Plan
Combine all Exp 17/18-verified bounds (`z_pick=44.72`, `T1` at `r1_in=6.425, r1_out=7.45, z_rim=142.725, z_dip=115.385`, `Ethanol` at `169.51, 174.22, z_rim=75.405, z_dip=61.340`) with just two remaining T2 micro-tightenings (`r2_in=6.55`, `z_t2_rim=143.045`) to verify a **`967.330 mm`** 20-move protocol end-to-end.

## Entry 20 (after experiment 19, 2026-12-02T10:30:41Z)

## Experiment 19 Analysis: 15-Micron Pinning of T2 Rim Height

### Results
- **Moves 1–12**: **ZERO CRASHES**, all events triggered cleanly (`C04` picked `44.75`, `T1` entered `115.43`, `Ethanol #1` entered `61.36`, `C03` picked `44.76`), confirming our Exp 18-tightened T1 parameters (`r1_in=6.425, r1_out=7.45, z_rim=142.725, z_dip=115.385`) together with `z_pick=44.72` and Ethanol `(169.51, 174.22, z_rim=75.405, z_dip=61.340)`.
- **Move 13 (approaching T2 rim at `z = 143.045`)**: crashed at `[128.31, 173.80, 143.10]`. Combined with Exp 17 (`z_t2_rim = 143.060` SAFE), this pins T2's exact rim height to **`z_t2_rim ∈ (143.045, 143.060]`**!

### Experiment 20 Plan
Restore `z_t2_rim = 143.060` (proven safe in Exp 17) while combining Exp 18/19's tighter verified T1 (`r1_in=6.425, r1_out=7.45, z_rim=142.725`) with `r2_in = 6.55` to verify a **`967.382 mm`** 20-move protocol end-to-end. If it passes with zero crashes and all 6 events, we submit it verbatim; otherwise we fall back to Exp 17's already-verified **`967.520 mm`** 20-move protocol.

## Entry 21 (after experiment 20, 2026-12-02T10:31:38Z)

## Final Summary: Experiment 20 Verification, Key Findings & Unresolved Details

### Experiment 20 Result (Final Verified Protocol)
- Executed our 20-move **`967.382 mm`** protocol (`Col#11 C04 -> T1 -> Ethanol -> Col#5 C03 -> T2 -> Ethanol -> Start`) verbatim with **`crashed_in_move: null`** and `final_position = [240.0, 105.0, 179.99]`.
- All 7 protocol steps executed cleanly in exact required order with two distinct colonies (`C04` and `C03`):
  1. Move 1: touched agar (`44.99`), picked up **`C04`** (`44.74`) via direct diagonal bounce at `(140.5315, 108.0798, 44.72)`.
  2. Move 4: entered **T1** liquid (`115.34`) via diagonal V-dip inside T1 (`z_rim=142.725`, `z_dip=115.385`).
  3. Move 9: entered **ethanol** (`61.44`) near front-left inner corner `(169.51, 174.22, 61.34)` after front-bypassing T2 at `Y=173.40`.
  4. Move 12: touched agar (`44.97`), picked up **`C03`** (`44.76`) via direct diagonal bounce at `(115.9996, 120.1062, 44.72)`.
  5. Move 15: entered **T2** liquid (`116.01`) via diagonal V-dip inside T2 (`z_rim=143.060`, `z_dip=115.990`, `r2_in=6.55`).
  6. Move 18: entered **ethanol** (`61.39`) via direct tangent dive from T2 exit to `(176.50, 175.0828, 61.34)` and direct diagonal exit over the front rim `(182.9136, 174.22, 75.405)`.
  7. Move 20: returned to exact start position `[240.0, 105.0, 180.0]`.

### What Was Learned
1. **Orthographic Camera Calibration**: Jointly calibrating all 11 printed grid lines with pin positions across multiple experiments yielded an exact, zero-jitter orthographic mapping (`s = 3.972084 px/mm`, `u0 = 30.3854`, `v0_y = 853.8603`, `v0_z = 938.9985`), matching all 12 non-antialiased RGB deck features to within half-pixel quantization (`±0.126 mm`). Static image pixels showed `0` differences across runs, while reported Z values carry ~`0.05–0.08 mm` Gaussian measurement noise on deterministic replay physics.
2. **Deck Physics & Exact Calibrated Boundaries (Nozzle Z = Pin Tip Z + 37.5 mm)**:
   - **Pin collision geometry**: Zero extra horizontal pin collision radius (`r_pin ≈ 0.0 mm`); horizontal wall collisions snap `final_position[2]` to `wall_rim_z + 37.5`. Because all solid obstacles are vertical prisms from `Z = 0` and `pin_length_mm = 37.5` exceeds every container's rim-to-liquid depth, the nozzle always remains well above rims during dipping.
   - **Agar & colony picking**: Agar surface is flat at `44.91 ± 0.02 mm`, floating-pin vertical crash occurs ~`2.12 mm` deeper (`42.79 mm`), and lateral motion while submerged in agar crashes above ~`0.50 mm` horizontal travel (Exp 3). Colony pickup triggers between `z = 44.72` (picked in Exp 13, 15, 16, 17, 19, 20) and `44.75` (missed in Exp 18), ~`0.17–0.20 mm` below agar — shallow enough that direct diagonal entry/exit bounces stay well under `0.50 mm` submerged travel and eliminate 4 vertical moves. Pickup radii are ~`0.12–0.14 mm` smaller than pixel-included radii (`C04`: `0.56 mm` hits, `0.617 mm` misses; `C03`: `1.425–1.429 mm` hits, `1.449 mm` misses).
   - **Tubes T1 & T2**: `T1` center `(98.09, 180.73)`, `r1_in ∈ [6.425, 6.44)`, `r1_out ≤ 7.45`, rim `142.72 ± 0.02`, liquid `115.39 ± 0.01` (`115.385` hits); `T2` center `(128.42, 181.36)`, `r2_in ∈ [6.55, 6.63)`, `r2_out ∈ (7.545, 7.56]`, rim `∈ (143.045, 143.060]`, liquid `116.00 ± 0.02` (`115.99` hits).
   - **Ethanol box**: Rim `75.40 ± 0.01` (`75.405` clears), liquid meniscus `∈ (61.340, 61.345)` (`61.340` hits 8/8 times), inner left wall `∈ (169.40, 169.50]` (`169.51` clears), inner front wall `∈ (174.00, 174.22]` (`174.22` clears), outer right wall `∈ (217.25, 217.50]`.
3. **3D Geodesic Optimization**: Across all 132 ordered colony pairs, **`Col#11 (C04) -> Col#5 (C03)`** minimized total 3D obstacle-clearing travel. Combining rim-hugging convex-hull crossings, diagonal V-dips inside T1/T2, a front-bypass around T2, a direct tangent entry dive into Ethanol #2, and direct diagonal agar bounces reduced total nozzle travel from `1351.88 mm` (conservative Exp 2 protocol) down to **`967.382 mm`** in **`20` moves** (compared to the unconstrained zero-wall lower bound of `755.02 mm`, with ~`212 mm` irreducible mandatory rim crossings).

### What Remains Unresolved
- Exact millimeter coordinates of unprobed non-binding features (the 9 unselected colonies' IDs/radii, exact dish outer wall radius, rack height, and ethanol box back/outer-left/outer-front edges beyond `±0.13 mm` pixel quantization), as none of these constraints are active on the optimal trajectory.
- Sub-0.05 mm residual margins on `r2_in` (`6.55` vs `6.63`), `eth_in_xmin` (`169.40..169.51`), `eth_in_ymin` (`174.12..174.22`), and `r1_out` (`≤ 7.45`), which together represent less than ~`0.3 mm` of theoretical remaining distance.

### Final Submission
Writing the exact Exp 20 verified 20-move protocol (`967.382 mm`, padded to 200 steps by repeating `[240.0, 105.0, 180.0]`) to `submission/moves.jsonl` and submitting after validation with `check_submission`.
