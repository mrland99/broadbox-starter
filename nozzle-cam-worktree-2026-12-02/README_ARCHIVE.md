# nozzle-cam worktree archive (8 December 2026)

Snapshot of Talha's local `nozzle-cam` worktree of broadbox-starter (last changed about 2 December 2026), pushed so the
local copy can be removed. Its git link was broken, so these files were never committed before.

- 1,128 files, everything the folder's own `.gitignore` allows.
- Left out on purpose (ignored by `.gitignore`): `.venv/` (rebuildable), `runs/` and `.broadbox/` outputs, `__pycache__`,
  and `sandboxes/*/local/` and `sandboxes/*/private/` (the starter's rule: those never leave the computer).
- Also left out by nested `.gitignore` files (e.g. `mission-control/exports/`, `work/`): generated GIFs and scratch.
- Every file NOT on GitHub (15,388 files, 105 MB, everything above except `.venv` and byte-code) is in a verified
  compressed archive on Talha's Elements drive: `hackathon_archive_2026-12-08/nozzle_cam_not_on_github.tar.zst`.
