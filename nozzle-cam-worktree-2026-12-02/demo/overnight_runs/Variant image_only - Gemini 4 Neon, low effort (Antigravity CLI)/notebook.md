# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:39:40Z)

Initial hypothesis and plan:
- We know start_mm = [240, 105, 180], pin_length_mm = 37.5, grid_x_mm = [0, 50, 100, 150, 200, 250], and grid_y_mm = [5, 55, 105, 155, 205].
- The top and side cameras are orthographic (no perspective) and share the same pixels-per-mm scale and X offset.
- Therefore, a single safe observation experiment keeping the nozzle at start_mm = [240, 105, 180] will yield both top_image and side_image, from which we can calibrate the exact pixel-to-mm mapping (using the grid lines, pin length, and nozzle start position) and extract the 3D coordinates (X, Y, Z) of the agar plate, all colonies, tubes T1 and T2, the rack, and the ethanol box.
- Once we have the 3D geometry from the images, we can compute a collision-free, minimum-distance protocol for the 7-step workflow (pick colony A -> dip T1 -> wash ethanol -> pick colony B -> dip T2 -> wash ethanol -> return to start) and verify it experimentally in Experiment 2, refining margins/path if needed.

## Entry 2 (after experiment 1, 2026-12-02T09:41:55Z)

Experiment 1 results and image calibration:
- No crash, final_position = [240.0, 105.0, 180.15] (confirming ~0.15 mm measurement noise).
- From the grid lines in top.png and bed/nozzle/pin in side.png:
  - Scale: 3.972 px/mm in X and Z, 3.970 px/mm in Y.
  - Calibration check: pin tip at start_mm = [240, 105, 180] measured at (240.10, 104.95, 142.50) mm (expected Z = 180 - 37.5 = 142.50 mm) and nozzle bottom at Z = 180.01 mm.
- Extracted 3D deck geometry (pin_tip Z in mm; nozzle Z = pin_tip Z + 37.5):
  - 12 colonies on agar plate, including Colony 5 at (115.22, 118.93) r~1.45 mm and Colony 9 at (131.34, 111.12) r~1.07 mm (closest large colonies to T1, T2, ethanol, and start).
  - Agar plate: X=[82.24, 168.09], Y=[47.52, 133.41], agar top Z=7.55 mm (nozzle Z=45.05); dish wall X=[81.24, 169.10], Y=[46.51, 134.42], rim Z=13.34 mm (nozzle Z=50.84).
  - Rack: X=[74.94, 144.93], Y=[171.95, 198.15], top Z=59.92 mm (nozzle Z=97.42).
  - Tube T1 (left): center (98.10, 180.77), inner X=[91.56, 104.65], Y=[174.22, 187.32], rim Z=105.24 mm (nozzle Z=142.74), liquid Z=78.05 mm (nozzle Z=115.55).
  - Tube T2 (right): center (128.44, 181.40), inner X=[122.02, 134.86], Y=[174.97, 187.82], rim Z=105.49 mm (nozzle Z=142.99), liquid Z=78.55 mm (nozzle Z=116.05).
  - Ethanol box: outer X=[167.59, 217.44], Y=[172.20, 202.18], inner X=[169.60, 215.42], Y=[174.22, 200.16], rim Z=38.02 mm (nozzle Z=75.52), ethanol Z=23.92 mm (nozzle Z=61.42).
- Next hypothesis: A full 7-step protocol using direct 3D diagonal transfers that clear all rims/walls (including clearing T2 when moving from T1 to ethanol) will complete all 7 steps without crashing in Experiment 2, and the event nozzle_z reports will confirm exact surface heights for final path optimization.

## Entry 3 (after experiment 2, 2026-12-02T09:43:17Z)

Experiment 2 results:
- Move 1 (direct diagonal from start to Colony 10 at (134.73, 105.58, 44.5)) succeeded: pin tip touched agar at nozzle_z = 44.98 mm (matching our 45.05 mm image estimate to 0.07 mm) and picked up colony C10 at nozzle_z = 44.7 mm.
- Crashed immediately in Move 2 at [134.58, 105.84, 44.89] — still below the agar surface (44.98 mm).
- Revised hypothesis: moving laterally while the pin tip is submerged in solid agar causes a crash. Lifting vertically above the agar surface (e.g. to nozzle_z = 46.0 mm) before lateral travel will prevent the crash and allow the rest of the 7-step protocol to complete.

## Entry 4 (after experiment 3, 2026-12-02T09:43:39Z)

Experiment 3 results:
- Vertical lift to nozzle_z = 46.0 mm after picking Colony C10 completely fixed the agar crash.
- Moves 1-9 succeeded cleanly:
  - Agar surface: nozzle_z = 44.95 mm, C10 picked at 44.73 mm
  - T1 liquid entered at nozzle_z = 115.42 mm (image estimate: 115.55 mm)
  - Ethanol entered at nozzle_z = 61.42 mm (image estimate: 61.42 mm, exact!)
- Move 10 crashed at [172.0, 174.05, 75.43] because the diagonal exit from (172, 176.5, 59.5) to (172, 170.5, 77.5) crossed the ethanol box front wall (y = 174.22, rim Z = 75.52 mm) while still at Z = 75.43 mm.
- Revised hypothesis: lifting vertically to (172.0, 176.5, 77.5) before moving to Colony 9 will clear the ethanol box wall and complete all 7 protocol steps without crashing.

## Entry 5 (after experiment 4, 2026-12-02T09:44:37Z)

Experiment 4 results:
- Move 10 (172, 175.0, 78.5) cleanly exited the ethanol box and cleared the front wall.
- Move 11 touched agar at 44.96 mm and picked up colony C05 at 44.68 mm, but crashed at [131.46, 111.31, 44.61] because the shallow diagonal entry dragged the pin laterally (~1 mm) through the solid agar.
- Revised hypothesis: entering and exiting agar strictly vertically (45.5 -> 44.6 -> 45.5 mm) for both colonies will eliminate lateral drag in agar and allow the entire 7-step protocol to complete without crashing.

## Entry 6 (after experiment 5, 2026-12-02T09:46:21Z)

Experiment 5 results:
- Vertical agar entry/exit (45.5 -> 44.6 -> 45.5 mm) succeeded cleanly for both Colony C10 and Colony C05, and T2 liquid was entered at nozzle_z = 115.99 mm (matching our 116.05 mm image estimate to 0.06 mm).
- Crashed in Move 19 at [135.08, 180.79, 143.11] because the diagonal move from T2 center (128.4, 181.4, 144.8) to ethanol (182, 176.5, 77.5) dropped below T2's rim (142.99 mm) before clearing T2's right outer wall (x = 135.87).
- Revised hypothesis: Adding a T2 right-rim clearance point (137.0, 178.0, 144.2) and routing T1->ethanol in front of T2 via (105.5, 171.0, 144.0) with >= 1.0 mm 3D clearance on every obstacle will complete all 7 steps with zero crashes and ~1057 mm total travel.

## Entry 7 (after experiment 6, 2026-12-02T09:47:56Z)

Experiment 6 results:
- SUCCESS! All 7 protocol steps completed in 23 moves with zero crashes (crashed_in_move: null, final_position: [240.0, 105.0, 179.99]), total distance 1056.73 mm:
  1. Picked colony C05 (nozzle_z = 44.53)
  2. Entered T1 liquid (nozzle_z = 115.42)
  3. Washed in ethanol (nozzle_z = 61.48)
  4. Picked colony C08 (nozzle_z = 44.41)
  5. Entered T2 liquid (nozzle_z = 115.97)
  6. Washed in ethanol (nozzle_z = 61.29)
  7. Returned to start [240, 105, 180]
- Next step: Optimize the trajectory further (using direct diagonal entries/exits into the ethanol box and closer colony pair) while maintaining >= 1.0 mm 3D clearance, then verify in Experiment 7 before submitting.

## Entry 8 (after experiment 7, 2026-12-02T09:48:52Z)

Experiment 7 results and final summary:
- Experiment 7 verified the optimized 20-move protocol (C10 -> T1 -> direct diagonal ethanol dip -> C05 -> T2 -> direct diagonal ethanol dip -> direct return to start) with zero crashes (crashed_in_move: null, final_position: [240.0, 105.0, 180.03]) and total nozzle travel distance 1029.40 mm.
- What was learned:
  1. Orthographic top and side images calibrated against the bed grid lines and pin length (37.5 mm) yield sub-0.1 mm 3D coordinates for all deck objects (agar surface nozzle_z ~44.95 mm, T1 liquid ~115.4 mm, T2 liquid ~116.0 mm, ethanol ~61.3 mm, tube rims ~142.8-143.0 mm, ethanol rim ~75.5 mm).
  2. Moving laterally while the pin tip is submerged in solid agar causes a crash; vertical entry/exit (45.4 -> 44.5 -> 45.4 mm) avoids this completely.
  3. Routing T1->ethanol in front of T2 and using direct diagonal ethanol entries/exits reduces total travel to 1029.40 mm in 20 moves while maintaining >= 1.0 mm 3D clearance from all walls and rims.
- What remains unresolved:
  - Slight further reductions (~10-20 mm) might be possible by tightening clearance margins below 1.0 mm or using smaller colonies, but 1.0 mm clearance provides a robust safety buffer against measurement/positioning noise (~0.15 mm). Ready to submit.
