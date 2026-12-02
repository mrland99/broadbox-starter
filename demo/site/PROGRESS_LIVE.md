# Showcase page progress (newest first)

- Step 1 (done): read the brief, the specification, the nozzle-camera instructions and sandbox.py; loaded the
  frontend-design and dataviz skills. Installed playwright-core into ~/broadbox/.pwtools (uses system Chrome).
- Step 2 (done): design plan. Colours from the rig itself: PEI sheet green-grey #3E483E (hero band), grid ink
  #CDD2C3, Prusa orange #FA6831 (nozzle and the one primary action), agar #F5E196, colony #E66E50, tube blue
  #1E5AC8; cool paper #F4F6F2 / ink #172019 (light), #161B17 / #E6EBE4 (dark). Type: Archivo only, using its width
  axis (wide 118 for headings, normal 100 for text), tabular figures for coordinates (no monospace). Layout: left
  aligned; one bold element (the live explorer on a full-bleed print-sheet band); quiet prose sections, tables for
  facts and the version comparison, no card grid. Review vs brief: dropped a decorative page-wide grid background
  (grid appears only where it is the calibration reference), no eyebrow labels, no em dashes.
  Extra beyond the brief: "show only what the agent knows" toggle, where the map becomes a mosaic of your own
  photos placed as if everything were flat on the bed, so raised things land in the wrong place (the parallax
  problem the agent must solve); a seven-step protocol tracker with the sandbox's pick/dip/wash/crash rules.
- Step 3 (in progress): building index.html. Stills for reduced motion written to stills/.
- Step 3 (done): index.html built (explorer, question with side-view diagram, two readers, how it works,
  versions, key facts, scoreboard from inline JSON, bench, limits, team).
- Step 4 (in progress): headless tests with playwright-core + system Chrome (scripts in ~/broadbox/.pwtools:
  test_site.js drives the explorer, shots.js takes section screenshots). First pass: no console errors, no
  horizontal scroll at 1440 or 390, pick C01 and dip into T1 work, crash detection works. Fixed: heading too
  big, thumbnails not filling slots, pane headers misaligned, diagram lens placement, version table widths.
- Step 4 (done): final test pass. No console errors at 1440x900 (light and dark) or 390x844; no horizontal page
  scroll; reduced motion moves the nozzle instantly and swaps GIFs for stills; driving test picks C01, dips it in
  T1 (protocol step 2 reached) and a low sideways move crashes on the T1 rim as expected. Scoreboard checked with
  made-up sample numbers in a scratch copy only (bars, failed rows, axis, tooltip); the page itself still says
  pending everywhere. Bar colours run through the dataviz validator (blue plus a deliberate grey for emphasis).
- Left to do: fill the scoreboard JSON when results exist; add the after-incubation tube photos tomorrow.
