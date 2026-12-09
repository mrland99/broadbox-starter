# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:43:26Z)

Initial hypothesis and plan:
- All labware bounding boxes, liquid/agar heights, and pin_length_mm (37.5 mm) are known.
- The fixed overhead camera views the PEI bed grid at z = 0 mm and colonies on the agar surface at z = 7.4 mm. Because the camera's (Xc, Yc, Zc) and orientation are unknown, colonies at z = 7.4 mm will have perspective parallax relative to the z = 0 grid plane.
- Experiment 1: Move the nozzle from start [240, 105, 180] to [100, 70, 100] (pin tip at z = 62.5 mm, well above the dish rim at 13.3 mm and safely clear of T1/T2/wash_box). This will give us grid_px, colonies_px, and pin_tip_px at z = 62.5 mm, allowing us to fit the z = 0 mapping and measure parallax.
- If parallax is non-negligible, a second measurement at another (x, y, z) will uniquely determine (Xc, Yc, Zc) so we can map all 12 colonies accurately to mm.
- Finally, we will optimize the choice of two colonies and 3D collision-free trajectory to minimize total nozzle travel distance (distance_mm), verify the complete protocol in an experiment, and submit.

## Entry 2 (after experiment 2, 2026-12-02T09:44:30Z)

Experiments 1 and 2 results:
- Both runs completed without crashing, giving 24 total grid_px observations (at z = 0) and two pin_tip_px observations at z_tip = 62.54 mm ([100, 70]) and z_tip = 62.52 mm ([150, 110]).
- The z = 0 grid fits a 2D similarity transform with RMS error 0.59 px (scale ~9.10 px/mm, rotation ~0.75 deg).
- Perspective parallax is large and matches a pinhole camera looking straight down from (Xc, Yc, Zc) = (123.76, 90.21, 92.51) mm, with optical center pc = (999.9, 800.5) px (k_u = 3.0863, k_v = 3.0852, agreement to 0.04%).
- At z_agar = 7.4 mm, the parallax scale factor is k_agar = 1.08695. Applying this correction yields exact (x, y) coordinates for all 12 colonies (e.g., C03 at (115.27, 119.02), C05 at (131.43, 111.11), C08 at (157.84, 82.43), etc.).
- Next: optimize the pair of colonies and 3D collision-free trajectory to minimize total nozzle travel distance (distance_mm) for the 7-step protocol, then verify the complete protocol in Experiment 3.

## Entry 3 (after experiment 3, 2026-12-02T09:48:03Z)

Experiment 3 result:
- Move 1 succeeded: the pin tip touched the agar at nozzle_z = 45.0 mm and picked up colony C04 at nozzle_z = 44.69 mm, confirming our parallax-calibrated colony coordinates are accurate.
- Move 2 crashed immediately at [140.29, 107.77, 44.83] (still below the agar surface at nozzle_z = 44.9 mm). This contradicts the assumption that diagonal exit directly from z = 44.5 mm is safe: moving laterally while embedded in the agar crashes the pin.
- Updated hypothesis: the pin must enter and exit the agar vertically (e.g., from z = 45.5 mm straight down to z = 44.5 mm and straight back up to z = 45.5 mm) before any lateral motion.
- Next (Experiment 4): add vertical 1 mm approach/retract moves at C04 and C05 and run the full 7-step protocol.

## Entry 4 (after experiment 6, 2026-12-02T09:49:41Z)

Final summary (after Experiments 4-6):
- Experiment 4 verified that adding vertical 1 mm approach/retract moves into/out of the agar at C04 and C05 allows the entire 7-step protocol to complete without crashing (25 moves, 1018.65 mm travel).
- Experiment 5 tested tighter clearances and revealed that the wash_box wall is > 2 mm thick (crashing at (169.5, 174.0, 75.44)), while confirming that tighter agar approach/retract (z = 45.1 -> 44.5 -> 45.1), off-center tube entry (T1 at (101, 177.5)), and direct T1-to-wash clearance in front of T2 all work cleanly.
- Experiment 6 verified the final 24-move protocol (996.60 mm total nozzle travel) using the safe wash_box interior (171.0, 175.5) and (180.0, 175.5): all 7 steps completed in order (pick C04, dip T1, wash, pick C05, dip T2, wash, return to start [240, 105, 180]) with zero crashes.
- What was learned: (1) overhead camera parallax is large (Zc = 92.51 mm, optical center (123.76, 90.21) mm) and must be corrected to map colonies at z = 7.4 mm accurately; (2) lateral motion while embedded in agar crashes the pin, so vertical entry/exit is required; (3) wash_box walls are > 2 mm thick.
- What remains unresolved: further marginal distance savings (~10-20 mm) might be possible by probing exact wall thicknesses and rim geometries, but 996.60 mm is already verified crash-free with comfortable safety margins in only 6 experiments. Ready to check and submit.
