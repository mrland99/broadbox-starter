# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T09:15:06Z)

I expect the bed grid to give the camera rotation and approximate scale. Two known tip positions at agar height should directly calibrate the agar plane. The shortest route should exploit diagonal approaches and departures at tube and wash rims.

## Entry 2 (after experiment 3, 2026-12-02T09:17:18Z)

The two near-agar pin references give about 9.91 pixels/mm. The first route touched agar without a recorded pickup, then hit T1 at its outside radius during ascent. I will aim closer to the colony centers and put an explicit clearance waypoint at the outside of each rim on ascending approaches and descending departures.

## Entry 3 (after experiment 7, 2026-12-02T09:19:47Z)

Experiments 4–7 isolated three constraints. A vertical withdrawal freed the pin after agar contact, a 3.2 mm wash-wall inset admitted the pin, and a vertical final descent prevented drag on C05. Experiment 7 completed the full sequence. I will optimize waypoint locations with those constraints represented explicitly.

## Entry 4 (after experiment 9, 2026-12-02T09:22:15Z)

Experiment 9 completed the shortened C04 → T1 → ethanol → C03 → T2 → ethanol → start route with no crash. Its 25 changing moves total 969.752 mm. The near-surface image calibration and explicit outer and inner rim crossings worked, as did the front-wall wash exit. The tested geometry is feasible; global distance optimality remains unresolved.
