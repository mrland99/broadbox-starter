# Next-level plan: how Colony Picker beats the field by 12:30 PM

Written 2 December 2026, about 5 AM, by a planner told to read our work as a rival team and a judge would.
Talha asked for the recommended decisions to be auto-approved; each one is in **bold** so he can veto it on waking.

## 1. Verdict

Against ProtoCopilot we have the deeper science (an agent that finds a hidden 3D deck with its own camera and acts
on it, plus a real robot and real tubes). But they have what a judge sees in ten seconds and we lack: a real AI
model run end to end, compared across models, with numbers. Against MelanomaBox and MPRAbox we are weaker on
whether the question matters and on a stated human reference, but stronger on a link from simulation to a bench.
Against GRNBox we lose on evaluation design, and against CodonBox on the notebook: GRNBox scores three hidden
worlds with a budget that binds, while we score one deck by distance alone; CodonBox scores the agent's
explanation, and we have never produced an agent notebook. On the BroadBox criteria we are today "Not ready for
review" (hard failure C3), with V8 and V10 open and an empty scoreboard, so the plan fixes validity first, then
puts a real agent on stage, then wins the demo.

## 2. Our weaknesses, ranked as a rival would attack them

1. **No AI agent has ever run our sandbox, on the "Build the agent" day.** There is no `runs/` folder and no
   `~/broadbox-trials`. The Mission Control demo is "a scripted story, not an AI agent"
   (`mission-control/README.md:24`), and the page scoreboard is "pending" in every row
   (`demo/site/index.html:577-584`). Worse, the built-in `broadbox-trial` subagent cannot see our photos: the lab
   server returns one text block (`src/broadbox/mcp_server/lab.py:59-61`), and photos arrive as file paths.
2. **The sandbox fails its own check.** A 5 AM `check`: `probe_then_protocol` scored 1,117 mm and the "true
   answer" 1,705 mm, averaged over the three check worlds. The page still calls the true answer "the shortest
   travel we know is possible" (`index.html:580`). A fix (`planned_reference`) is in progress but not re-checked.
3. **The score rewards cutting corners and gives no partial credit.** Any failure counts as 100,000
   (`sandbox.py:647`), and `check` says distance "takes only 7 different values". The shortest simulated route
   has the smallest clearances, so it is the one most likely to crash the real robot. The day-1 question promises
   "reliably", yet each answer is replayed once, on one deck, with no tolerance for real error.
4. **The budget does not bind (V8).** We allow 20 experiments of up to 13 photos each. The shipped strategy uses 2
   experiments, and builder B solves 30 of 30 decks with 1. The page's "active perception on a budget"
   (`index.html:493`) is disproved by our own numbers.
5. **A shortcut does not behave as labelled (V10, D5).** In heights_given the flat-grid shortcut scores 2,404 mm
   against 2,087 for the sensible program and "gets 97,595 of the 97,913 that experimenting adds".
6. **The photos are a colour lookup, not vision.** The agent gets exact RGB codes
   (`instructions-nozzle-camera.md:41-44`). Photos have no noise, distortion, blur or lighting; all twelve colonies
   share one colour (`sandbox.py:365`), and there are no bubbles or contamination. The reference segments with a
   2-level colour tolerance (`_nozzle_camera_scan.py:34`). The camera numbers are a stand-in "estimated from the
   videos", Max's real file is not in, and the Arducam's field of view was never measured.
7. **Simulated success says little yet about real picking.** A pick is pure geometry, with no transfer
   probability, agar give or pin flex. The morning-after check has no after photos, guessed thresholds
   (`mission-control/README.md:131`), no uninoculated control and no purity readout.
8. **One deck per run.** A trial is n = 1; GRNBox scores the mean of three worlds per round.
9. **Weak information hygiene for trials.** A trial agent with a shell can read every file on the laptop,
   including builder notes that print hidden ranges (`builder_b_NOTES.md`). Its numbers are only a rough look.
10. **The story sprawls.** We have three variants, two web apps, a hardware bridge and two GIF sets, but no single
    number or human reference ties them together.

## 3. What the competitors do that we do not

| They have | Who | Our answer today |
|---|---|---|
| A multi-model benchmark (Claude against Qwen2.5-VL 3B and 7B; IoU, ordering, latency) | ProtoCopilot | None |
| A green, amber or red verdict per step, with the best frame as evidence | ProtoCopilot | A step rail from simulated events; no camera evidence |
| Several hidden worlds per round, scored as a mean | GRNBox, CodonBox | One deck per run |
| Reserved conditions; a budget that forces choices | GRNBox | None; 1 to 2 of 20 experiments needed |
| The notebook as the scored object | CodonBox | No notebook exists |
| A stated human reference score | MPRAbox (r = 0.763) | None |
| A polished page with real numbers | All four | Polished page, empty scoreboard |

ProtoCopilot's weak points are ours to exploit. They test 4 videos; Claude's mean IoU is 0.28 (start within 5 s:
23 %); the tool works after the fact ("real-time" is on their "What's next" slide); it watches but never acts;
and its truth is hand labels. We can verify a robot's steps live, against physical ground truth, on as many
labelled frames as we like, and then act on the verdict.

## 4. The plan (5:00 AM to 12:30 PM)

Every agent prompt carries the standing rules: never touch gs://mcl-archive; no `/tmp`; no `rm`; no SendMessage
to a running workflow agent; at most three build agents at a time; the main session commits; nothing on helium.

**P1. Close C3 and correct the reference claim.** 0.5 h, low risk.
- Build: finish `planned_reference` in `sandbox.py`, record its clearances in the specification, and change the
  page's true-answer row to "planned with the true deck by our route planner".
- Wins: makes the sandbox submittable; a rival reads our review sheet first.
- Done when: `check` shows 0 hard failures, and the reference is at or below the best strategy on 60 decks.

**P2. Run real AI agents now, on a frozen copy.** 1 h hands-on, runs take 2 to 3 h; medium risk.
- Build: start `broadbox serve --variant nozzle_camera` from a git worktree at the current commit, so later edits
  cannot change a running trial. Use "scientist starts it" mode, because the agent needs a shell to open the PNGs.
  - Agent A: `claude -p` (Opus) with a fresh `CLAUDE_CONFIG_DIR` under `~/broadbox-trials/` (no user memory),
    plus the AGENTS.md shell paragraph.
  - Agent B: `codex exec` on a second seed.
  - Agent C, if limits allow: heights_given as an easier contrast.
- Watch live with `mission-control/app.py --latest` and export the GIF. A separate agent scores each notebook
  blind with `review/notebook-rubric.toml`. Also record a no-experiments answer (`baselines/no-experiments.json`).
- Wins: the Day-2 deliverable, ProtoCopilot's model comparison, and CodonBox-style notebook evidence.
- Done when: at least one run has submitted, and its scores, notebook excerpt, behaviour ratings and GIF are on
  the page, labelled "rough look". A failed run still counts: we show the step reached and the crash cause.

**P3. A robustness score on reserved perturbed decks.** 2 h, medium risk.
- Build: in `evaluate`, replay the protocol on 16 hidden copies of the deck (from the hidden seed), each perturbed
  by stated real-rig errors:
  - printer position about ±0.1 mm;
  - pin length ±0.2 mm;
  - agar tilt up to 0.5 mm;
  - tube position ±0.3 mm.
- Add the results `robust_success` and `min_clearance_mm`.
- **Decision: a protocol counts as finished only if it completes on the true deck and on at least 12 of 16
  copies.** Re-plan the reference with clearances above the perturbations, so C3 still holds.
- Wins: makes "reliably" a number and ends the reward for razor margins. This gives reserved conditions in the
  GRNBox sense without changing the answer format. It should also sink the flat-grid shortcut; otherwise record a
  D5 note.
- Done when: check passes, the reference strategy reaches ≥ 0.9 on 60 decks, and a zero-margin copy falls below
  0.5.

**P4. Make looking cost something.** 1 h, medium risk.
- Build: `cost(request, public)` in `public.py`, at 1 credit per experiment plus 0.25 per photo (the other
  variants take no photos). **Decision: nozzle_camera budget of 10 credits.** Update the instructions and spec.
- Wins: V8, and "active perception on a budget" becomes true.
- Done when: the reference spends about 6 to 7 credits and solves 60 of 60 decks, and "photograph everything"
  runs out.

**P5. The Step Verifier: a vision copilot that beats ProtoCopilot at its own game.** 2.5 h, medium risk.
- Build `mission-control/verify.py`: for each step reached, it sends the nozzle-camera frame to Claude (vision,
  structured JSON). Claude returns a green, amber or red verdict, a one-line reason and an evidence crop.
  - The verdicts appear on the step rail, and a red one triggers voice and Slack (the alert pattern from
    `mcp-terra`).
- Build `verifybench.py`: about 80 simulated step frames with planted faults, scored against the sandbox's own
  events, Opus against Haiku.
  - The planted faults: missed colony, bubble picked, wrong tube, skipped wash, tip above the liquid.
- Run the IoU that ProtoCopilot reports on our two real rig videos, using the phase starts in
  `demo/make_sync_gif.py`.
- Wins: it is live rather than after the fact, uses physics ground truth instead of hand labels, has many times
  their sample, and gives verdicts the robot can act on.
- Done when: the benchmark table and confusion matrix are on the page, and a red verdict fires the voice and
  Slack alerts. Cut the real-video IoU first.

**P6. Morning-after biology as the outcome measure.** 0.5 h (Talha, 8:30), low risk.
- Build: photograph both tubes against the same page, lamp and angle as before. Add uninoculated broth from the
  same batch, incubated overnight, as the negative control. Run `turbidity.py`, and streak cloudy tubes for purity
  (read tomorrow; say so).
- Wins: it closes the loop from pixels to growth, the only living readout in the field.
- Done when: the after photos and the colour depth kept (tubes and control) are on the page and spoken by Mission
  Control.

**P7. Simulation against reality at the bench.** 1.5 h; high risk, because it needs bench check 3.
- Build: run bench check 3, then `look_around.json` for six real Arducam photos. Measure the field of view with
  `hardware/calibrate.py`, put the values into `private/variants.json`, and render the same requests in the
  simulation for a side-by-side panel.
- Stretch: an air replay of the agent's protocol with Z raised 60 mm, dry run first.
- Wins: it answers "does the simulation say anything about real picking?" with a picture, and replaces stand-in
  numbers (V16).
- Done when: the panel and the measured field of view are on the page. Cut the air replay first.

**P8. Realistic photos as a second world.** 3 h, plus 1.5 h for the strategy; high risk.
- Build: a variant `nozzle_camera_real` (flag `photo_realism`, hidden parameters private). It adds:
  - radial lens distortion;
  - defocus blur that grows with distance from the focus plane;
  - vignetting and a glare spot;
  - sensor noise;
  - colonies varied in colour and size;
  - 3 to 6 look-alike bubbles that give no pick.
- The colour key becomes "approximate", with every assumption in the spec, tuned to P7's real photos where they
  exist.
- Wins: fixes weakness 6, and gives worlds of different difficulty under one question (V17).
- Done when: the adapted reference solves at least 50 of 60 decks. **Cut line: otherwise by 11:00 it ships only as
  a page panel.**

**P9. A human reference.** 0.5 h, low risk.
- Build: Max or Meril solves two decks in the showcase explorer, set to "only what the agent knows".
- Done when: the human row is on the scoreboard (as with MPRAbox).

**P10. Pre-review against V1 to V17.** 0.75 h, low risk.
- Build: a fresh reviewer agent with `review/rubric.toml`, fixing each fail or noting it.
- Done when: no "no" answer is left without a note, and check is clean.

**P11. Presentation.** 1.5 h, low risk.
- Fill the scoreboard JSON: true answer, scripted reference, human, AI agents by model, named shortcuts, and the
  no-experiments answer. Add robustness, VerifyBench, simulation-against-reality and morning-check panels.
- Pitch, 3 minutes:
  - 0:00 `prototype_runs_synced.gif`: "a 300-dollar printer picks colonies".
  - 0:25 its only eye rides beside the nozzle, at an unknown pose.
  - 0:45 the real agent's run in Mission Control: photos tile the map, steps go green.
  - 1:30 the scoreboard: agent against human against shortcuts, with robustness.
  - 2:00 the Step Verifier catches a planted fault, with voice and Slack.
  - 2:30 the tubes, and what they do and do not prove.
- Live demo order: the Mission Control replay, then driving one pick in the explorer, then the morning check. Every
  step has a recorded GIF as a fallback.
- Done when: one rehearsal finishes within 3:00.

**P12 (stretch). A staged "map" answer** (T1, T2, wash and agar height in mm, scored on error) before the
protocol. 3 h, high risk. **Decision: start only if P1 to P4 are done by 9:30**; P3 already gives reserved
conditions. **Rejected for today:** three worlds inside one run, which would change every variant's answer format.
BroadBox already draws a fresh deck per run, and we show spread with the 60-deck bench and two to three agent
seeds.

| Time | Main session and agents | Talha |
|---|---|---|
| 5:00 to 5:45 | P1 verify; P2 launch | asleep |
| 5:45 to 8:30 | P3 and P4, P5, P8 (three agents) | asleep |
| 8:30 to 10:00 | P2 results onto the page; VerifyBench | P6, P7 |
| 10:00 to 11:30 | re-bench, check, P9; P8 cut decision at 11:00 | P7 panel |
| 11:30 to 12:30 | P10, P11 | rehearsal |

If time runs short, cut in this order: P12, the P7 air replay, P8 (page panel only), the real-video IoU, P4.
Never cut P1, P2, P3, P6 or P11.

## 5. Risks, and what success would and would not establish

**Risks.**
- The agent may fail on every deck; then we show where and why.
- P3 and P8 can break the shipped strategy; re-bench after each change, and keep P2 on the frozen copy.
- API limits could stall the work; at most three build agents run at once.
- Bench check 3 may fail, and P7 depends on it.
- No after photos would leave P6 empty.

**Does it run safely and as specified?** Not yet: C3 fails, and V8 and V10 are open. After P1, P3 and P4 it should,
in the simulation. The hardware bridge has limits and a dry run; bench checks 1 and 2 passed, and check 3 is
pending.

**What would good performance establish?** It would show that an agent can recover an unknown camera pose and the
3D layout of a deck from views it chose and a few touches on a budget. It would also show that the agent can plan a
seven-step protocol under our stated simplified physics, and, with P3, that the plan survives stated real-rig
errors.

**What would it not establish, and what would strengthen it?** It would not show that a real colony is
transferred, grows or stays pure. It would not show that the real robot succeeds, or that the agent copes with
image defects we did not model. A high score against a surrogate is performance against the surrogate. Stronger
evidence would come from:
- real photos matching simulated ones (P7);
- repeated real picks scored by turbidity against an uninoculated control, plus purity streaks (P6);
- several agent seeds and models;
- BroadBox's overnight runs against uninformed answers.
