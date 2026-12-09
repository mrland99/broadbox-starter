# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T07:52:37Z)

Initial hypothesis: The deck is fixed across experiments. One image-only experiment at a safe high Z can capture both top and side views; the dashed grid crossings give the px->mm scale and horizontal offset, and the side view gives object heights (bed at z=0). The dish/colonies, tubes (T1 left, T2 right), and ethanol box positions can then be read directly in mm. A working protocol is: descend to a colony (tip touches agar, picks colony), rise, move to T1, descend into liquid, rise, move to ethanol, descend into ethanol, rise, move to a different colony, descend, rise, move to T2, descend, rise, wash in ethanol, rise, return to start. Plan: (1) baseline high-Z experiment for images, (2) measure geometry, (3) probe heights with vertical moves at key XY, (4) test full protocol, then submit. Aim to minimize travel by ordering visits sensibly and using vertical-only descents at each target.

## Entry 2 (after experiment 7, 2026-12-02T08:01:55Z)

Results so far: (1) Baseline images calibrated with grid: 3.972 px/mm, X=(u-30.33)/3.972, Y=(853.65-v)/3.970, Z=(939-row)/3.97. Dish center ~(125,90) r~44, agar surface Z~7.56, wall top ~13.35. T1~(98.1,180.8), T2~(128.4,181.4), tube rim ~105.4, tube liquid ~78.3, tube floor ~13.6. Ethanol center ~(192.5,187.2), wall top ~38.0, liquid ~23.9, floor ~2.98. (2) Exp2: entered ethanol at nozzle Z=61.39 then crashed into box floor at Z=40.48 -> box floor tip ~2.98. (3) Exp3: T1 liquid entry 115.45, T2 116.05, agar touch ~44.9/pick ~44.5 at C04. (4) Exp4/5/6 failures revealed: lateral motion while pin tip is inside agar crashes; must pick and lift vertically. Also straight T1->ethanol leg passes over T2 and crashes into its rim unless routed above it. (5) Exp7 successful full protocol (C04 then C03) with distance ~1227 mm; all seven events occurred. Hypothesis now: distance can be cut by entering tubes through boundary points just inside the tube opening (r~5.5) at Z~147-148, routing over T2 at Z=146, lowering ethanol approach to Z~63 (above liquid) with exit at Z~88, and using adaptive high points. Testing optimized protocol next.

## Entry 3 (after experiment 12, 2026-12-02T08:12:15Z)

Final entry (after experiment 12).

Calibration and geometry: image scale ~3.972 px/mm; X=(u-30.333)/3.972, Y=(853.65-v)/3.970, Z=(939-row)/3.97. Start (240,105,180), pin length 37.5. Dish center (125.2,90.5), outer r~44.5, agar surface 7.56, wall top 13.35. T1 (98.1,180.8), T2 (128.44,181.4), tube outer r~7.68, inner r~6.68, rim 105.4, liquid 78.3. Rack top 59.95. Ethanol box outer x[167.4,217.4], y[172.4,202.5], inner x[169.6,215.4], y[174.5,200.5], wall top 38.04, liquid 23.93.

Key thresholds learned: ethanol entry nozzle ~61.3, ethanol floor crash ~40.5; T1 liquid ~115.4, T2 ~116.1; agar touch ~44.9, pick ~44.5. Lateral motion with the tip in agar crashes, so pick and lift vertically. Straight T1-to-ethanol crosses T2 and crashes; go over T2 at z~145. Enter tubes via a point just inside the opening (r=5.5) at z~147-148, then descend vertically. For ethanol, the critical clearance is the wall band; keep the pin above the wall top when crossing.

Experiments 7-12: exp7 conservative full success ~1226.9 mm; exp8 v3 ~1109.5 mm; exp9 v4 ~1076.4 mm; exp10 v5 ~1057.6 mm; exp11 v6 ~1053.9 mm; exp12 v7 ~1049.7 mm. All six later protocols completed all seven steps without a crash, picking C04 then C05 and washing in T1 then T2. The best colony order is C04=(140.27,107.59) first, C05=(131.34,111.12) second; this pair/order beat all other tested pairs.

Final v7 protocol (20 commanded moves, 21 positions including start; distance ~1049.68 mm): pick C04 at z44 after approach z46.5; enter T1 at (100.845223,176.034105,147.0), dip (98.1,180.8,114.0), exit via (103.587445,181.171410,146.0); cross over T2 via (119.479951,182.247070,145.0) and (137.204188,183.446709,145.0); wash at E1=(176.5,176.5,63.0), dip z60, exit z80; pick C05 at z44 after approach z46.5; enter T2 at (128.666756,175.904676,147.5), dip (128.44,181.4,114.0), exit via (133.917678,181.895017,148.0); wash at E2=(182.0,186.0,63.0), dip z60; return directly to start (240,105,180). Checker `checkpath_tip.py` reports no collisions (ignoring intentional tube-interior lateral warnings). Submission uses this path and repeats the final position to fill 200 steps.

Unresolved/limits: the protocol uses small but experimentally verified margins at the tube rims and ethanol walls; a slightly shorter path may exist by optimizing the over-T2 plateau and wash points, but further gains appear to be only a few mm and carry collision risk. The final submission is the proven v7 path.
