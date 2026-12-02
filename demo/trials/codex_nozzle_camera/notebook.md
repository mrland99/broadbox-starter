# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T10:05:41Z)

Initial working theory: the camera is a rigid, downward-looking pinhole camera, so print-sheet grid crossings across several known nozzle translations and two heights can determine its rotation, lateral offset, focal scale and lens-height offset. The same two-height views can then recover the heights and true XY locations of rims and colonies; vertical probes will measure agar and liquid heights and test camera-body clearance. I will first survey at high Z with several calibrated translations, then probe selectively and test a complete protocol. The final path should use shallow diagonal approaches and rim-clearance waypoints, rather than unnecessary travel at a globally high Z. Uncertainty: every deck geometry and camera extrinsic parameter is initially unknown, and a camera collision may constrain which colonies are usable.

## Entry 2 (after experiment 1, 2026-12-02T10:06:41Z)

Experiment 1 completed without contact. The grid moves vertically in the image when nozzle X changes, and horizontally when nozzle Y changes; both world axes project with negative sign. Ground spacing is about 2.40 px/mm at Z190 and 3.20 px/mm at Z140. This supports a focal length near 478 px and lens height about nozzle Z+9 mm, with lens XY approximately nozzle+(-1,-23.3) mm. Elevated objects have larger translation disparity as expected. The ethanol rim's disparity is approximately 3 px/mm, implying a rim near 40 mm. The tube openings are outside these photos, so their apparent long blue walls cannot yet locate the tops. A second high survey over the rear will locate and measure both openings. Colony/dish calibration can proceed from the first photos.

## Entry 3 (after experiment 3, 2026-12-02T10:08:37Z)

Experiment 2 revealed both tube openings and provided translation disparity near6.15 px/mm at nozzle Z200, putting the tube rims near130 mm. Experiment 3 then reached all four targets without a crash: T1 liquid at nozzle123.71, T2 at134.13, ethanol42.83, agar33.67 and colony C08 pickup33.22 at XY(143,89). Thus T1/T2 liquid heights are roughly101.9/112.3 mm, ethanol21.0 mm and agar11.9 mm after subtracting the21.8-mm pin. The finite-depth multi-target probe worked; no separate destructive height probes were needed. Grid/colony numerical fitting now estimates f475.0 px, lens dz8.29 mm and lateral offset(-1.19,-23.42), and colony plane11.82 mm, consistent with direct contact. The shortest safe protocol must account for tall tubes and their mutual occlusion during T2-to-ethanol travel, not simply draw a straight line between liquid points.

## Entry 4 (after experiment 5, 2026-12-02T10:10:43Z)

Experiments4 and5 directly probed solid rims to resolve uncertainty in perspective-derived heights. The ethanol wall at(121.8,167.8) stopped the nozzle at62.04; T1's annulus at(166.78,172.17) stopped it at152.68. Subtracting pin length gives rim heights40.24 and130.88, close to the image estimates39.96 and130.86. The earlier approximate ethanol opening bounds were revised from roughlyX67..123 to fitted X64.85..120.76,Y149.77..185.80; outer bounds are X62.65..122.88,Y147.72..187.93. Tube centers are T1(159.280,172.173),T2(192.724,171.343); opening radii about6.53. The rack occupies approximatelyX139.7..214.7,Y154.6..184.7 at height59.5. The dish center is(119.309,79.902),outer radius44.162,rim14.379. Candidate path optimization will use distinct inner/outer rim waypoints because a diagonal crossing of an annular wall below its rim would crash even when its endpoints appear safe.
