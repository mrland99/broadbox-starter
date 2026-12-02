# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:03:03Z)

Initial hypothesis: the camera is a rotated perspective projection looking vertically down. Grid crossings calibrate the bed-plane transform, but elevated colonies require a height correction. Two pin observations at known elevated positions can identify that correction. With colony coordinates recovered, straight segments routed just above vessel rims and rack edges should yield a compact collision-free protocol. The pin tip is nozzle Z minus 37.5 mm.

## Entry 2 (after experiment 2, 2026-12-02T09:04:42Z)

Experiments 1–2 touched agar without crashing. The 50 mm pin displacement spans 494 pixels, versus about 455 pixels for 50 mm on the bed grid: this supports the height-dependent perspective hypothesis. A similarity transform calibrated directly at agar height gives colony centers, including C03=(115.217,118.900), C04=(140.437,107.521), and C05=(131.312,111.070). Planning will compare colony pairs and constrain tube entry/exit to the openings while clearing the tube walls and rack.

## Entry 3 (after experiment 3, 2026-12-02T09:06:34Z)

Experiment 3 contradicted full-route success: both agar contacts occurred but no colony pickups were reported, and the final departure from ethanol crashed at nozzle Z about 75.38. Tube and first wash transfers otherwise cleared obstacles. The pickup failure may reflect insufficient pin compression/contact depth rather than image calibration; next test will descend vertically at C04 and observe its pin pixel position. The final wash needs an explicit rim-clearance exit.

## Entry 4 (after experiment 4, 2026-12-02T09:07:23Z)

Experiment 4 picked C04 at nozzle Z≈44.51 during a vertical descent at the predicted coordinate, confirming calibration and showing that mere agar contact is insufficient. Continuing down eventually crashed at Z≈42.74, so final pickup depth is set to 44.4, safely between pickup and overtravel thresholds. The ethanol departure must clear the inner wall (about 2 mm inside its external box), not merely the external edge; the route now constrains that crossing above Z=75.6.

## Entry 5 (after experiment 7, 2026-12-02T09:09:32Z)

Experiments 5–6 exposed agar scraping: lateral motion while the floating pin is compressed can crash on either departure or a shallow approach. Experiment 7 added vertical approach/release between Z45.1 and Z44.4 at both colonies and completed every intended event without a crash, ending at the commanded start. This is the validated fallback. Further optimization will compare going around T2 versus above it and use explicit inner/outer rim waypoints to reduce excess lifting.

## Entry 6 (after experiment 9, 2026-12-02T09:11:28Z)

Final findings: direct calibration at agar height recovered colony positions; pickup requires slight pin compression, and vertical approach/release avoids scraping. Tube and ethanol transfers must clear both rims and surrounding obstacles. Experiment 8 validated a shorter path around the front of T2. After comparing all ordered distinct colony pairs and optimizing pickup positions with a 0.30 mm image-localization margin, experiment 9 validated the final C04→T1→ethanol→C05→T2→ethanol→start protocol with no crash and both correct pickups. The submitted route is exactly experiment 9: 24 changing moves, computed travel 975.553168 mm, followed by repeated start positions through step 200. Nine experiments were used. Remaining uncertainty: camera measurements are noisy and the geometric optimization is local, so global shortest-path optimality is not claimed; final-route execution itself was successful.
