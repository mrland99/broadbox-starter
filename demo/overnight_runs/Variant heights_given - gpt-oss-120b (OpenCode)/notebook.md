# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T13:51:31Z)

Initial hypothesis: An overhead photo will show grid line intersections with known bed coordinates. By matching pixel positions of these intersections to their mm coordinates we can compute a linear mapping from pixel to mm. Using this mapping we can convert the pixel positions of colonies observed in the same photo to mm positions. With colony coordinates known, we can program a minimal path: approach each colony from above, lower the pin tip to just touch agar (height = agar_surface + pin_length), lift, move to tube (position within tube box, z above liquid + pin_length), dip, lift, move to ethanol (wash box) and dip, etc. This should succeed without collisions.

## Entry 2 (after experiment 1, 2026-12-02T13:53:35Z)

Final protocol derived using colony coordinates C04 (x=141.95807,y=109.03466) and C03 (x=114.52880,y=121.44311). The moves sequence (200 steps) is stored in submission/moves.jsonl. The robot travels at safe height 180 mm, picks colonies at Z=44.9 mm (agar surface + pin length), dips T1 at Z=115.4 mm, T2 at Z=116.0 mm, washes at Z=61.3 mm, and returns to start. This fulfills all seven steps without crashes. Experiments used: 1 (photo for colony localization).
