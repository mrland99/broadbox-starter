# Notebook

A read-only copy, kept by BroadBox. Add entries with write_notebook; an entry cannot be changed later. One entry holds at most 20000 characters.

## Entry 1 (before any experiment, 2026-12-02T08:56:32Z)

Initial hypothesis: the camera is an unknown overhead perspective camera, so the printed bed grid will establish its planar mapping but agar-height colony positions need parallax correction. A photographed pin tip at a known elevated 3D location, followed if necessary by another non-collinear reference, should identify that correction. With pin length 37.5 mm, agar contact is at nozzle Z 44.9 mm; liquid entry is at Z 115.4 (T1), 116.0 (T2), and 61.3 (wash). I expect a safe protocol to pick two distinct colonies, enter each tube through its roughly 13 mm opening, and enter the ethanol through its top. The most direct paths must clear the dish rim, tube rims, rack, and wash walls with the entire hanging pin. First obtain a camera measurement at a known tip position; then fit the geometry and test a complete conservative route before shortening it. Competing risks are an incorrect height/parallax mapping versus collisions caused by diagonal approaches or pin-shaft clearance.

## Entry 2 (after experiment 2, 2026-12-02T09:01:48Z)

Experiments 1 and 2 both completed without contact, as predicted. Their grid and elevated-pin measurements strongly reject using the bed mapping directly for colonies: the fitted overhead perspective camera is about 92.43 mm above the bed, with optical axis near (123.83,90.31) mm and bed scale 9.101 px/mm. Grid residual is 0.49 px and pin residual about 0.03 mm. Correcting to agar height places C03 near (115.284,118.941), C05 near (131.392,111.028), and C02 near (113.175,112.273); these are promising because of their proximity to the back of the plate. The next hypothesis is that rim-level waypoints and a front-side detour around T2 allow a substantially shorter complete route than lifting everywhere to the start height. The tube approach and withdrawal must cross their wall annuli above the top, and the first T1-to-wash leg must avoid T2. Geometry and candidate trajectories will be calculated locally from the public boxes and these camera measurements.

## Entry 3 (after experiment 3, 2026-12-02T09:07:37Z)

Experiment 3 completed the entire geometric route without a crash and entered both tubes and ethanol in the expected order, but neither agar contact reported a colony pickup. Thus the clearance hypothesis is supported, while the current contact targeting is not yet validated. The targets were shifted toward colony edges to save distance and approached diagonally. Competing explanations are a residual camera-model error, a pickup footprint smaller than the apparent colony disk, or first-contact occurring before the diagonal endpoint. The next experiment will target the inferred center of C04 with a vertical descent and modest 0.4 mm compression, ending there for a direct low-height photographic comparison. This separates targeting/first-contact problems from the route geometry.

## Entry 4 (after experiment 4, 2026-12-02T09:08:36Z)

Experiment 4 picked up C04 at the predicted center and the photograph put the pin within roughly 1.4 pixels of that colony, supporting the perspective calibration. Agar touch occurred near nozzle Z44.96 and pickup near Z44.54. This suggests the earlier Z44.78 endpoint was insufficient for pickup; it does not yet isolate contact depth from the former edge targeting. The full-route retest will use Z44.5 for both picks and a larger 0.4 mm interior margin within the inferred colony disks. Tube and wash geometry will remain at the previously successful clearances.

## Entry 5 (after experiment 6, 2026-12-02T09:10:21Z)

Experiment 5 successfully picked C04 but crashed on the first diagonal withdrawal while the pin was still engaged with agar. Experiment 6 added vertical withdrawals and completed C04 pickup, T1 transfer, and the first wash, confirming that diagnosis; it then crashed during the shallow diagonal approach to C05 before pickup. Thus agar contact needs essentially vertical motion during both engagement and disengagement, and the successful steep first approach should not be generalized. The next route will approach each colony at Z45.4 (0.5 mm above nominal agar contact), descend vertically to Z44.5, and retract vertically to Z45.4 before proceeding. All tube and wash legs have passed so far.

## Entry 6 (after experiment 7, 2026-12-02T09:11:12Z)

Experiment 7 completed all seven protocol steps without a crash: C04 pickup, T1 entry, ethanol, C05 pickup, T2 entry, ethanol, and return to the commanded start. Both agar operations used vertical engagement/retraction between nozzle Z45.4 and Z44.5. This validates the perspective correction, the distinct-colony selection, the tube/rack detour, and the conservative rim paths. A copy of this successful request is saved locally as a fallback. The remaining optimization is to reduce unnecessary clearances and corner detours while retaining these contact mechanics. The next full-route test will reduce geometric margins and wash-wall inset; any failure location will identify which assumed boundary needs more clearance.

## Entry 7 (after experiment 8, 2026-12-02T09:13:17Z)

Experiment 8 again completed the full protocol without a crash, using the reduced tube, rack-bypass, and wash clearances. Its calculated travel is 974.215 mm. This supports tube inner radius at least 6.3 mm, a safe outside bypass at 7.75 mm, wash interior accessible 2.2 mm inside the outer walls, and 0.2 mm vertical rim clearance. Local comparison of the leading colony pairs with tighter geometry gives almost equal paths for C04/C05 and C04/C03; C04/C05 remains shorter by about 0.01 mm under current estimates. The next test narrows the known-clearance geometry modestly, leaving vertical colony contact depths unchanged.

## Entry 8 (after experiment 10, 2026-12-02T09:16:05Z)

Experiment 9 succeeded at 972.340 mm with 0.1 mm rim clearance, tube gate radii 7.6/6.4 mm, a 7.6 mm T2 bypass, and wash inset 2.1 mm. Experiment 10 then deliberately moved left inside the ethanol to measure its hidden inner wall. It stopped at X169.25, consistent with a wall near X169.5 (about 2 mm thick), allowing for finite motion sampling and report noise. This contradicts the possibility of a substantially thinner wall that would permit a much shorter corner. I will retain a little over 2 mm wash inset. Remaining reductions are small: vertical contact excursion, liquid overtravel, and clearance around already identified tube and rim boundaries.

## Entry 9 (after experiment 12, 2026-12-02T09:19:29Z)

Experiment 11 completed the reduced vertical contact sequence at 971.588 mm. Experiment 12 also picked C04 and cleared T1 and the T2 detour with 0.03 mm rim margins, but crashed during the first vertical ethanol descent at (169.53,174.13). That contradicts treating the approximately 2 mm wall inferred from the coarse horizontal probe as an exact safe boundary. The earlier (169.60,174.20) corner was successful, so the inner wall/corner lies between these targets or the public bounds have rounding. Restore the previously successful 2.10 mm wash inset while leaving the passed tighter tube geometry unchanged, then test the remainder of the protocol.

## Entry 10 (after experiment 13, 2026-12-02T09:21:27Z)

Experiment 13 completed the corrected tight route at 969.806 mm. The successful path uses 0.03 mm rim clearance and 7.53/6.47 mm tube gate radii, but the wash corner retains the verified 2.10 mm inset. Both C04 and C05 are picked with 0.3 mm nominal compression and 0.2 mm nominal staging clearance. The next small contact test will distinguish whether the public liquid surfaces themselves are sufficient for dipping and whether 0.23 mm agar compression and 0.1 mm agar clearance suffice. The current successful request is retained for fallback; no untested path will be submitted.

## Entry 11 (after experiment 15, 2026-12-02T09:24:48Z)

Final findings and submission: experiment 15 completed the exact selected protocol without a crash. Its ordered events were C04 pickup, T1 liquid entry, ethanol entry, C05 pickup, T2 liquid entry, and ethanol entry, followed by the commanded return to (240,105,180). There were no extra colony pickups or tube entries. The submitted file copies those 25 positions exactly and pads steps 26 through 200 with the start position, giving calculated travel 969.0331979728905 mm after 15 experiments. check_submission accepted the file format.

What was learned: overhead camera parallax is substantial and two known elevated pin references, together with the bed grid, locate the agar-height colonies. The fitted camera height is approximately 92.45 mm, with bed scale 9.10 px/mm. Shallow agar touch alone did not pick a colony; modest compression did. Horizontal travel while engaged with agar can crash, so the second approach and both withdrawals are vertical; the first steep direct approach was separately validated. Tube rim crossings, the front-side T2 bypass, and the ethanol corner were shortened and replayed successfully. The wash corner at (169.53,174.13) failed, while (169.60,174.20) succeeded, so a coarse inner-wall probe could not justify treating 2 mm wall thickness as exact.

Correction to experiment 15's rationale: its estimate that the removed bypass waypoint lay within 0.001 mm of the replacement segment was incorrect. The actual local calculation printed 0.060873 mm deviation. The complete experiment nevertheless directly verified the replacement segment and all subsequent operations; the final route does not rely on the mistaken estimate.

Unresolved: the exact camera parameters and colony boundaries remain uncertain at the measurement-noise scale, and public labware dimensions do not specify every inner boundary precisely. A mathematically global shortest route has not been proved. The submitted route retains the experimentally successful coordinates, surface levels, and clearances, with no changes after the final full-protocol test.
