# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T08:57:35Z)

A downward-looking perspective camera should fit a similarity transform on the bed grid, with features above the bed enlarged about a common principal point. I expect two known, separated pin-tip positions at the same elevation to identify that enlargement and let me transform the colony centers at the agar elevation. The listed surface heights, plus 37.5 mm for the pin, should predict the printer Z for contact. For routing, I expect shallow dips with diagonal approaches and departures to save travel if the pin stays inside the dish rim, tube mouths and wash box opening while below their tops.

## Entry 2 (after experiment 3, 2026-12-02T09:02:05Z)

The first high pin position was outside the camera frame, contrary to the expectation that it would provide a visible reference. Lowering the pin recovered a visible elevated reference and exposed substantial perspective enlargement. A shallow direct move to (115.05, 118.94, 44.61) cleared the dish rim and picked C03. The two visible pin references fit a camera height of about 92.5 mm and a bed scale of 9.10 pixels/mm. The calibrated C03 center is about (115.28, 118.95), consistent with the pickup. I will use aperture and outer-rim constraints to optimize the route. In particular, a direct descending line from T1 to the wash box runs close to T2, so the plan needs explicit clearance there.

## Entry 3 (after experiment 4, 2026-12-02T09:05:00Z)

Experiment 4 completed the C04 to T1 and C03 to T2 sequence, with both ethanol entries and a return to start. The route is 977.14 mm over 21 changing moves. This supports the aperture model at the first set of margins and confirms that passing in front of T2 avoids an extra tube entry. The next route will test narrower clearances at the tube mouths and wash box, and shallower contact endpoints. The baseline is a verified fallback.

## Entry 4 (after experiment 5, 2026-12-02T09:06:25Z)

Experiment 5 reached both liquids and both ethanol dips and cleared the new waypoints through move 21, but neither agar contact picked up a colony. The shallow 44.81 mm endpoints and small XY shifts changed together, so this does not isolate a pickup threshold. A fixed-XY depth staircase at both proposed points will test whether the depth is responsible. The separate west-wall scan stopped at X=169.4 mm after reaching X=169.5 mm, consistent with an effective wall thickness near 2 mm at that section.

## Entry 5 (after experiment 6, 2026-12-02T09:07:17Z)

The fixed-XY staircase in experiment 6 picked both C04 and C03 at commanded Z=44.73 mm after 44.75 mm and shallower contacts failed. This resolves the earlier misses as insufficient agar depth. I will use 44.72 mm, which worked during the full baseline and sits just below the bracket. The T2 diagnostic reached 134.90 mm and stopped at 134.95 mm along the positive X radius. Relative to the nominal center (128.4, 181.3), that supports an effective inner radius near 6.5 mm. The probe collision occurred after the protocol portion of that experiment.

## Entry 6 (after experiment 7, 2026-12-02T09:09:31Z)

Experiment 7 verified the submitted route end to end. It picked C04, entered T1, washed, picked C03, entered T2, washed again and returned to the commanded start with no collision. The replay has 21 position-changing moves and 969.748793 mm of calculated travel, 7.393 mm shorter than the first successful route. C04 then C03 was the shortest pairing in the search over all 12 colonies, both sides of the T2 detour and both modeled wash exits. Two visible pin elevations resolved camera perspective, the fixed-XY staircase resolved the pickup-depth failure, and the wall scans bounded the tighter route. The exact clearance around the full circumference of each opening and the global shortest path remain unresolved. A nominal zero-clearance calculation for the leading pairs reached 967.22 mm in the same geometric model. The verified route keeps small margins around the rounded dimensions.
