# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T08:56:52Z)

Initial hypothesis. The orthographic images should be sufficient to reconstruct a common pixel scale, deck coordinates, and the outer boundaries and functional heights of the objects. A stationary image at the start will let me test agreement between the grid spacing and the known pin length, and locate the colony centers and vessel openings. I expect a route that crosses rims just above their tops and reaches each liquid just below its surface to travel less than one that lifts the pin to a single global clearance height. The first full rehearsal should distinguish a usable image model from one that needs contact-height or clearance calibration.

## Entry 2 (after experiment 1, 2026-12-02T08:59:57Z)

Experiment 1 finished at the start without contact. The top grid gives 3.97 pixels/mm, and the 149-pixel side projection of the pin agrees. The images place agar contact near printer Z 45.05 mm, the plate rim near 50.84 mm, the tube rims near 142.74 and 142.99 mm, tube liquids near 115.55 and 116.05 mm, and the ethanol rim and liquid near 75.52 and 61.42 mm. The geometry supports the variable-height routing hypothesis. There is a separate obstacle on the first transfer to ethanol: the direct descending line from the left tube passes through the right tube's wall. I will compare travel via either side of the right tube and search distinct colony pairs before the first full replay.

## Entry 3 (after experiment 2, 2026-12-02T09:04:12Z)

Experiment 2 completed the whole route. It picked C04 first and C03 second, entered T1 and T2 in order, entered ethanol after each tube, and returned without a crash. The computed length is 976.40 mm in 21 changing moves. For the same pair the shortest route around the back of T2 was 1.75 mm longer, and even an optimistic bound through the top of T2 was 5.21 mm longer. The events put agar contact near Z 44.95, T1 liquid near 115.48, T2 liquid near 116.07, and ethanol near 61.3–61.4. This supports the route geometry and provides a testable basis for reducing the clearance and dip margins.

## Entry 4 (after experiment 3, 2026-12-02T09:06:13Z)

Experiment 3 crossed all rims and returned without a crash, supporting the smaller geometry clearances. It touched agar at both planned sites but recorded neither pickup. T1 also failed to register a dip at Z 115.42, while T2 and both ethanol entries registered. Both colony XY positions and the target Z changed from experiment 2, so the missing pickups could be a depth requirement or an edge-of-colony effect. I will hold the refined XY positions fixed and descend in short vertical increments at each contact to distinguish those explanations and bracket the contact thresholds.

## Entry 5 (after experiment 4, 2026-12-02T09:08:13Z)

Experiment 4 isolated the contact depths while preserving the refined route's XY targets. Both colonies were collected at the same XY that missed in experiment 3, so depth explained those misses. The first successful commanded levels were 44.73 for both pickups, 115.39 for T1, 116.00 for T2, and 61.30 for both ethanol entries. The preceding levels, respectively 44.78, 115.42, 116.05, and 61.35, missed the corresponding action. The commanded steps are more precise than the noisy event Z reports. This run also confirmed the full sequence with all refined clearance waypoints.

## Entry 6 (after experiment 5, 2026-12-02T09:10:13Z)

Experiment 5 confirmed that the bracketed contact depths work without intermediate stops. It collected C04, entered T1, washed, and collected C03. It then collided while crossing the T2 annulus at constant Z 143.04085. The refined route had crossed T2 at Z 143.14585, so the assumption that the lower optical clearance was sufficient is contradicted. I will restore the demonstrated T2 crossing height while retaining the shorter trajectories and the measured contact depths.

## Entry 7 (after experiment 6, 2026-12-02T09:11:01Z)

Experiment 6 verified the exact changing moves in the submission. It picked C04 for T1, washed in ethanol, picked C03 for T2, washed again, and reached the start without a crash. The final path uses 21 changing moves over 970.160464 mm, 6.24 mm shorter than the first successful rehearsal. The two camera views recovered the deck geometry, the fixed-XY sweeps separated agar touch from pickup, and the failed low T2 crossing established where the optical height needed correction. The submission repeats the exact start position through step 200. The exact subpixel wall boundaries and the absolute minimum travel remain unresolved. T2 uses the clearance demonstrated by the successful replays.
