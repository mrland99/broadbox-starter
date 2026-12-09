# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T08:00:07Z)

Hypothesis: first take a photo experiment (move above plate, high z) to get colony pixel positions and grid crossings, fit homography px->mm, then pick colonies by descending to agar_z+... pin tip at agar: nozzle z = 7.4+37.5=44.9 approx.

## Entry 2 (after experiment 9, 2026-12-02T08:01:34Z)

Final: homography from grid fit gave colony mm; pin needed ~(-0.8,-1.0)mm offset correction (found via pin_tip_px). Experiment 9 completed full protocol (C10->T1, wash, C05->T2, wash, home) with no crash. Safe heights: clear tube rims by approaching from outside (y=168) at z146, wash exit z90. Unresolved: path not minimised further; offset only validated for C10 and C05.
