# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:10:33Z)

Initial hypothesis: the orthographic grid and known pin length suffice to estimate XY centers and Z thresholds. Straight diagonal transfers through waypoints just above vessel openings and the dish rim should shorten the route compared with horizontal transfers at a common clearance height. First acquire both images at the known start pose.

## Entry 2 (after experiment 6, 2026-12-02T09:11:58Z)

The images give 3.973 pixels/mm from the grid, consistent with the pin length. Side view predicts agar Z about 45, tube rims about 143, and ethanol liquid about 61.5. A shallow Z 44.65 pick with a vertical withdrawal picked C08, while Z 44.8 touched agar without pickup and Z 44.45 followed by diagonal departure crashed near the pick. T1 liquid appeared at Z 115.4. Raising T1 departure from 145 to 151 moved the crash from T1's own rim to T2's left rim, so the ethanol transfer must skirt or overfly T2. Plan to optimize separate approach and departure waypoints using the image-derived obstacle shapes.

## Entry 3 (after experiment 8, 2026-12-02T09:13:24Z)

Experiments 7 and 8 both completed. Moving the first pick from C08 to C04 and the second from C04 to C05 cut the modeled distance from 1020.21 to 1007.85 mm. Both tours passed behind T2 during the T1-to-ethanol transfer. The main remaining route alternative is passing in front of T2, which should let the first ethanol dip be closer to the next colony.

## Entry 4 (after experiment 13, 2026-12-02T09:15:44Z)

Final result: the front-of-T2 transfer in experiment 9 saved about 10 mm versus the rear route, and experiment 10 confirmed that the first wash can lead directly to the second agar contact. Experiments 11 and 12 cleared T2 but hit the west wall of the ethanol box at different X positions near Z 75.3, showing that the descent must clear the full wall thickness. Experiment 13 moved the second dip east so the descent stayed above the lip through the inner wall edge. It picked C04, entered T1, washed, picked C05, entered T2, washed, and returned to start without a crash. Its exact commanded route totals 992.1758 mm over 18 position-changing moves. The submission reuses that route and pads with the start position. The minimum achievable travel and the exact rim clearances are unresolved.
