# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T07:57:59Z)

Initial hypothesis: geometry given; only colony positions unknown. Plan: one photo experiment with pin tip hovering just above agar to calibrate pixel->mm (grid crossings on bed plane + pin tip at agar height), compute colony positions with a homography, then test full protocol. Clearances: tube rims 105.6 -> nozzle >=144 when crossing; liquid dip T1 nozzle ~112, T2 ~113; wash box rim 37.9 -> nozzle >=76, dip nozzle ~58; agar pick nozzle ~44.5.

## Entry 2 (after experiment 2, 2026-12-02T07:59:09Z)

Exp2: no colony pickup at C03 (missed) and crash at move 9 when pin touched agar during a diagonal move (dragging = crash). Pin tip at agar height appeared ~1.7mm off in photo: parallax/magnification at agar height (~8% about centre ~(123.4,89.5)), fitted from the two tip observations. Corrected colony positions (C03 -> 115.12,119.11; C05 -> 131.39,111.17). Revised: approach colonies from above, descend vertically.

## Entry 3 (after experiment 3, 2026-12-02T07:59:13Z)

Final: exp3 protocol completed all steps (C03->T1, wash, C05->T2, wash, home) with no crash. Learned: agar-height parallax (~8% magnification) must be corrected; touching agar during lateral motion crashes, so descend vertically. Unresolved: path not fully distance-optimised (safety margins over tube rims and wash box kept generous); submitting the verified protocol rather than spending experiments on marginal travel savings.
