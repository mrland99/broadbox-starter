# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T13:36:49Z)

INITIAL HYPOTHESIS
Deck geometry (from public data): start (240,105,180), pin 37.5mm below nozzle. Dish circle center ~(125.1,90.4) r~44, wall 13.3, agar 7.4. T1 center (98,180.8) top 105.2 liquid 77.9; T2 center (128.4,181.3) top 105.6 liquid 78.5; ethanol box center ~(192.5,187) walls 37.9 liquid 23.8; rack X75-145 Y172-198 h60.
Plan: (1) one experiment that photographs the plate (grid crossings px<->mm mapping), touches the agar to verify its height, dips 2mm into T1 liquid and 2mm into ethanol to verify those surfaces and event names; ends over the plate so the pin tip appears in the photo as a calibration cross-check. Expected: agar contact at nozzle Z~44.9, T1 entry at Z~115.4, ethanol entry at Z~61.3.
(2) Compute colony mm positions from grid-crossing homography; pick colony pair minimizing route length; design a collision-checked minimal route start->A->T1->EtOH->B->T2->EtOH->start; rehearse it in experiment 2; refine and submit.
Key risks: exact heights have noise; dips may need to be slightly deeper; tube centers from bounding boxes.

## Entry 2 (after experiment 1, 2026-12-02T13:54:06Z)

Exp1 results: photo decoded via affine fit on 12 grid crossings (residuals <0.9px). Colony mm positions computed; agar contact event at nozzle z=44.96 (agar 7.46), T1 liquid entry at 115.32 (liquid 77.82), ethanol entry at 61.32 (liquid 23.82) — all match given heights. Affine: u=-136.9+9.10x+0.114y, v=1606.6+0.116x-9.094y; pin tip px back-projected to (125.5,90.6) vs commanded (125.1,90.4) — mapping validated.
Plan: route optimizer (Dijkstra over collision-checked via graph) picks A=C04 (141.93,108.97), B=C05 (132.05,112.87): route start->touch C04 -> T1 dip -> ethanol dip -> touch C05 -> T2 dip -> ethanol dip -> start, est. ~1083mm, 16 waypoints. Key insight: T1->ethanol transfer must route NORTH of T2 (direct diagonal crashes into T2); exits from dips must be vertical until above rim; EB dip shifted west to (185,187) to test wall location while shortening legs.
Hypothesis for exp2 (rehearsal): full protocol completes all 7 steps without crash; expected events: agar touch + picked C04 at z~45, T1 liquid entry at z~115, ethanol entry at ~61, C05 pick, T2 entry, ethanol, return.

## Entry 3 (after experiment 2, 2026-12-02T13:57:37Z)

Exp2 rehearsal: agar touch event fired at z=44.9 at C04's mapped position but NO pickup event, and the diagonal exit from the touch crashed in move 2. Final position [141.74,109.14,44.94] with pin_tip_px (1181.2,615.9) — comparing px->mm mapping of the tip (143.4,110.7) vs true (141.74,109.14) reveals a ~1.9mm systematic parallax offset: grid crossings calibrate the BED plane (z=0) but colonies/pin tips sit ~7.4-8mm high, projecting displaced from the camera axis. Camera model: apparent = C + H/(H-h)*(p_true - C). From exp2's anchor: with C=plate center, H~87-90mm. Hypothesis: parallax explains the missed pick at C04; corrected positions p_true = C + (1-h/H)*(app-C) with h~8.15. Exp3 probes all 12 colonies at parallax-corrected positions (probe order C12,C01,C06,C08,C10,C04,C05,C03,C02,C09,C11,C07; hover z=52, touch z=44.6) and ends parked at (125.1,90.4,80) for a high-anchor calibration point (tip at 42.5mm). Expect: pickup events naming the colonies hit, contact z values revealing colony heights, and the park anchor to fit the camera model (C,H).

## Entry 4 (after experiment 3, 2026-12-02T14:05:54Z)

Solved camera model from three anchors (exp1 tip h=22.45, exp2 tip h=7.44, exp3 tip h=42.49): H=90.47mm, camera axis C=(123.92,90.21); predictions match all anchors <0.1mm. Recomputed all 12 colony true positions. Re-planned: pair A=C08 (157.50,82.51), B=C05 (131.34,110.84); new route architecture: high approach hovers above tubes (T1 at z=150, T2 at z=154) with vertical descents, arcs around T2 at z=144.5-146, single dips T1 z=114.0 (tip 1.3mm under liquid 77.82), T2 z=115.0, ethanol z=60.5, exit at z=82, direct diagonal return to start. Total 1124.4mm, 18 moves, all 18 legs pass the collision checker. Dip/touch depths chosen from exp1/exp3 measured contact heights (T1 entry 115.32, ethanol entry 61.32, C08 pickup 44.65, C05 pickup 44.62). Rehearsing the exact protocol as exp4 before submission; expect events: pickup C08, T1 liquid, ethanol, pickup C05, T2 liquid, ethanol, return to start.

## Entry 5 (after experiment 4, 2026-12-02T14:06:01Z)

Exp4 dress rehearsal of the final protocol: 18 moves, 1124.42mm planned. All seven steps fired in order with no crash: pickup C08 (move 2, z=44.5), T1 liquid entry (move 5, z=115.37), ethanol entry (move 8), pickup C05 (move 11, z=44.65), T2 liquid entry (move 14, z=116.01), ethanol entry (move 17), final position (240,105,180.09). Camera-verified colony positions proven correct. Submitting the exact rehearsed protocol as the final answer: A=C08→T1, B=C05→T2, with tube hovers z=150/154, arcs at z=144.5 around T2, dips at z=114/115/60.5, ethanol exit z=82.
