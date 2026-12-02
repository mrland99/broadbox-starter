# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:09:09Z)

Initial hypothesis: orthographic images calibrated by the grid and 37.5 mm pin will locate colonies and vessel openings and heights accurately enough to plan a short collision-free route. A stationary first experiment will obtain images without risking contact. Subsequent tests will distinguish safe diagonal approach paths from paths blocked by vessel rims or the dish wall.

## Entry 2 (after experiment 1, 2026-12-02T09:10:33Z)

Experiment 1 returned no contacts as expected. Grid calibration is approximately 3.973 pixels/mm, x offset 30.3, top row = 854.5 - 3.973*y, side bed row 939. Tube centers are approximately (98.2,180.8) and (128.5,181.3); rims ~105 mm, liquids ~78 mm. Agar ~7.5 mm, dish rim ~13.4 mm, ethanol rim ~38 mm and liquid ~24 mm. This supports image-based planning. A direct T1-to-ethanol segment risks hitting T2; plan to skirt its front. Need confirm agar contact and liquid levels and ensure rim crossings occur above walls.

## Entry 3 (after experiment 3, 2026-12-02T09:12:49Z)

Experiment 2 confirmed agar at nozzle Z44.95 and pickup at Z44.51, with vertical overtravel to43 tolerated. Experiment 3 picked C04 but crashed immediately on diagonal departure while the tip remained below the agar. This contradicts the assumption that a diagonal lift from the pickup depth is safe: the floating pin permits vertical contact but lateral motion at that depth crashes. Revised route adds a short vertical withdrawal to Z46 after each pickup, as well as vertical approaches.

## Entry 4 (after experiment 5, 2026-12-02T09:14:27Z)

Experiment 4 completed T1 delivery, then hit the ethanol wall because the approach descended below the rim while still traversing wall thickness. The revised constraint maintains clearance to the inner opening. Experiment 5 completed C04 -> T1 -> ethanol -> C05 -> T2 -> ethanol -> start without a crash. Thus the geometry and vertical agar withdrawals are validated. Remaining work is distance refinement: compare colony pairs and ethanol exit sides, and reduce conservative travel while preserving measurable clearance.

## Entry 5 (after experiment 6, 2026-12-02T09:17:35Z)

Final result: experiment 6 validated the refined protocol without a crash: C04 pickup, T1 liquid, ethanol, C05 pickup, T2 liquid, ethanol, then commanded return to (240,105,180). The submitted file uses exactly this tested route, 24 position-changing moves and approximately 986.91145 mm commanded travel, followed by repeated start positions to fill 200 steps. Six experiments were used. Learned that agar contact requires vertical approach and withdrawal, vessel wall thickness must be cleared through the inner edge, and T1-to-ethanol travel must avoid T2. Image-derived geometry plus contact reports supported reduced clearances and a shorter corner wash path. Remaining uncertainty is subpixel geometry and measurement noise; the tested route retains clearance margins. Global shortest-path optimality is not established, though several colony pairs, ethanol exit directions, and local path refinements were compared computationally.
