# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:12:29Z)

The two cameras share an orthographic scale. I expect the grid spacing and the 37.5 mm pin in a stationary home image to locate the colony footprints, tube openings, wash area, rims and liquid levels. A direct diagonal can clear a rim if the tip is already above it at the crossing. I expect the shortest route to use two distinct colonies chosen jointly with the entry and exit points of the vessels. I will check the inferred heights and clearances against a replay of the resulting moves.

## Entry 2 (after experiment 1, 2026-12-02T09:17:12Z)

Experiment 1 showed all 12 colonies and both open tubes. A common fit to the grid gives 3.9713 pixels/mm, consistent with the roughly 149 pixels spanned by the pin. In nozzle coordinates the image implies agar at 45.05 mm, tube rims at 142.76 and 143.01 mm, tube liquids at 115.56 and 116.06 mm, and the wash rim and liquid at 75.52 and 61.42 mm. The geometry supports diagonal travel. A direct descending path from T1 toward the front-left wash corner appears to intersect T2, so I will compare routes that skirt its outer wall. I will also compare the front and left wash exits and enumerate distinct colony pairs.

## Entry 3 (after experiment 2, 2026-12-02T09:20:53Z)

Experiment 2 completed the 976.586 mm route without a crash. The pin picked C04, entered T1, washed, picked C03, entered T2, washed, and returned home. Liquid-entry readings were 115.47 mm in T1, 116.02 mm in T2 and 61.36–61.38 mm in the wash. The pickup events followed the initial agar contacts on the same moves, so the pin could reach the colony during the last part of the descent. The small clearance allowances appear conservative. The next comparison will use the second camera frame and these event heights to reduce excess travel while preserving the observed contacts.

## Entry 4 (after experiment 3, 2026-12-02T09:31:57Z)

Experiment 3 contradicted two parts of the tighter model. At fixed XY the agar first registered at the 44.83 mm command, and pickup followed at 44.72 mm, so I will keep the pick depth below first contact. T1 first registered at the 115.40 mm command. The pin then hit T2 on its way to the first wash, at reported XY (126.52,174.06) and rim Z 143.04. That XY is about 7.56 mm from the fitted T2 centre. The 0.13 mm clearance on the imaged radius was insufficient for this grazing pass. The larger detour in experiment 2 worked, and restoring that local clearance adds very little distance.

## Entry 5 (after experiment 4, 2026-12-02T09:34:53Z)

Experiment 4 restored the complete event sequence and returned home on move 32. The wider T2 detour cleared. Move numbers bound the ethanol level to [61.31,61.37) mm and the T2 level to [116.00,116.06) mm. The extra T1 wall probe after returning home stayed clear at 142.77 mm and hit at 142.71 mm. This localizes the T1 rim and confirms the direction of the small image-to-contact bias. I can now remove the measurement increments and use a single dip per target.

## Entry 6 (after experiment 5, 2026-12-02T09:38:58Z)

Final result. Experiment 5 replayed the 21 submitted position changes, picked C04 on move 1, entered T1 on 4, washed on 9, picked C03 on 12, entered T2 on 15, washed on 19, and returned to (240,105,180) on 21 without a crash. The submitted coordinates total 969.65657 mm of nozzle travel. Steps 22–200 repeat home. Jointly comparing the colony choices and fitting entry and exit points at the vessel rims reduced travel. The contact tests established the needed pick depth and the clearance for the close pass in front of T2. Subpixel wall positions and the exact continuous minimum remain uncertain. The submitted path is the shortest one verified in a full replay.
