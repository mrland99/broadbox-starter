# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:03:36Z)

I expect the bed grid to establish the camera rotation and scale. A pin photographed at a known XY on the agar plane should anchor the colony coordinates on that plane and reduce parallax error. I also expect a shorter route to be possible by approaching the liquids diagonally through the openings. I will test an off-center tube dip and a wash near the front-left corner before taking the first plate measurement. The tube and box walls, and any obstruction from T2 on the way out of T1, are the main geometric uncertainties.

## Entry 2 (after experiment 1, 2026-12-02T09:04:58Z)

Experiment 1 entered T2 at nozzle Z 116.05, supporting off-center entry. It hit the tube on the next descending transfer, only about 0.5 mm from the departure point. This contradicts the assumption that reaching rim height inside the opening is enough to leave it on a descending diagonal. The next path will cross the full tube wall above rim height before descending. The grid and colony pixels were captured, but the stopped pin was outside the photo, so the agar-plane calibration is still needed.

## Entry 3 (after experiment 2, 2026-12-02T09:08:36Z)

Experiment 2 cleared the full T2 rim, entered both requested liquids, and reached the agar. This supports the two rim waypoints when both ends of a transfer are below the rim. A point 3.5 mm inside the wash box's front and left edges is usable. The bed-grid estimate for C05 missed: its center was about 14.5 pixels from the pin, while its diameter was 21.6 pixels. I will use the local agar-plane pin reference, compare all distinct colony pairs, and model T2 as a circular obstacle during T1's exit to the first wash.

## Entry 4 (after experiment 3, 2026-12-02T09:14:12Z)

Experiment 3 completed the geometric route without a collision. Both tubes and both washes registered, including at the 2.15 mm box inset. Neither intended pick registered despite agar contact. The second pin reference differed from its bed-based prediction by about 23 pixels over a 42 mm baseline, so agar-plane magnification was underestimated. Camera scale alone may not explain the near-reference C05 miss. I will test a deeper, staged contact at a calibrated location to distinguish a depth requirement from a position error.

## Entry 5 (after experiment 4, 2026-12-02T09:17:06Z)

The staged C04 descent in experiment 4 produced a pickup on the second increment, ending at nozzle Z 44.58. Its first, shallower increment had registered only agar contact. Continuing down to 43.62 and immediately leaving diagonally caused a collision after about 0.6 mm of sideways travel. This supports a small additional press for pickup and a limit on lateral travel while compressed. The next route will use a single 0.34 mm press and omit the deeper increments.

## Entry 6 (after experiment 5, 2026-12-02T09:19:32Z)

Experiment 5 picked C04 directly, entered T1, and washed successfully at a 2.08 mm box inset. The long descending diagonal toward C03 collided right at its endpoint. The photographed tip was about 11 pixels from C03's center, within its approximately 14-pixel radius. The same press depth had worked on the steeper approach to C04. I will break the shallow C03 approach at the agar surface and make the final fraction of a millimeter vertical.

## Entry 7 (after experiment 6, 2026-12-02T09:24:01Z)

Moves 1–23 of experiment 6 completed the protocol in order. C04 was picked on move 1 and entered T1 on move 4. The first wash registered on 10. The short vertical finish picked C03 on 14, T2 registered on 17, and the second wash on 21. Move 23 returned home. Only the independent wall measurement after the return collided: a 2.08 mm inset admitted the pin, while 2.00 mm hit the wall. There is little room to shorten the wash by reducing that inset. I will retain the working route as a fallback while verifying the final path without the diagnostic extension.

## Entry 8 (after experiment 7, 2026-12-02T09:26:33Z)

The standalone experiment 7 completed all seven steps without a collision. It picked C04, entered T1, washed, picked C03, entered T2, washed again, and returned to the commanded start (240, 105, 180). Grid and pin measurements put the bed scale at about 9.10 px/mm and the agar scale at about 9.90 px/mm. Crossing the full tube rims above their tops and steepening the last 0.335 mm of the C03 descent resolved the observed collisions. The submission contains the exact 23 tested moves with stationary padding to 200 records. Their calculated total travel is 969.22124 mm. The precise submillimeter collision and pickup boundaries remain uncertain, and the route is the shortest verified here without a proof of global optimality.
