# Day 2 report: colony picker, nozzle-camera version (team E. Colinator)

Branch `talha/nozzle-camera`, 2 December 2026. All runs below are our own trials on a laptop (the agent could in
principle read local files), so they are a rough look, never official scores. Simulation numbers use a stand-in
for the hidden settings, estimated from our videos.

## 1. Is it good enough?

Our bar: the agent must hand in a protocol that finishes all seven steps (pick, tube T1, ethanol, a different
colony, tube T2, ethanol, home) with no crash and pure tubes, and that still finishes on at least 12 of 16 hidden
copies of its deck, each off by the stated rig errors (printer 0.1 mm per axis, pin length 0.2 mm, agar tilt 0.5 mm
across the dish, tubes 0.3 mm), within 10 credits (1 per experiment plus 0.25 per photo).

| Run (Claude Sonnet 5.5 unless noted) | Finished? | Hidden copies passed | Travel | Experiments | Credits |
|---|---|---|---|---|---|
| Scored trial 1 | yes | 16 of 16 | 1,270 mm | 7 | 8.5 |
| Scored trial 2 | yes | 14 of 16 | 1,090 mm | 7 | 9.25 |
| Four A/B runs (section 3) | 4 of 4 | 16 of 16 each | 1,204 to 1,455 mm | 6 to 8 | 8 to 9.75 |
| First trial (Claude Sonnet 5, older rules) | ran a full protocol, could not hand in (our tool bug) | not scored | 1,184 mm | 11 | old rules |
| Scripted reference strategy (no AI), 20 decks | 20 of 20 | 16 of 16 on every deck | 1,111 mm mean | 2 | 5 |
| Reference route planned on the true deck, 20 decks | 20 of 20 | at least 12 | 1,097 mm mean | 0 | 0 |
| Razor-thin route (true deck, no margin), 20 decks | 1 of 20 | about 8 of 16 | | | |
| Shortcuts (guess the layout; treat everything as flat), 20 decks | 0 of 20 | | | | |

So yes, by our bar: all six scored agent runs succeed, and every shortcut and the razor-thin route fail.

## 1b. The overnight BroadBox runs (version 1), experiment by experiment

![Overnight runs](media/overnight_runs_steps_map.png)

By the organizers' 10:38 AM update, 31 of 33 overnight runs handed in a protocol that beat random answers (967 to 1,362 mm); the two failures were both gpt-oss-120b, and Qwen4-Max's two runs are not in the transcript folder, so they are not in the map. Across
256 experiments, 116 crashed (45%): agents learn this sandbox by crashing early and then switching to full protocols
(73 full-protocol experiments in all). One run, Claude Opus 5.5 at maximum effort on heights given, never ran a full
protocol (at most 6 of 7 steps, 5 of 7 experiments crashed) and still handed in a protocol that scored 975 mm: the
workshop's "never running the deciding experiment", rewarded by luck. More experiments did not buy shorter routes:
Gemini 4 Neon (max) used all 20, crashing in 15, for 967 mm; GPT-6.2 Sol and Astra reached 969 to 970 mm in 5 to 7.

## 2. What goes wrong, and how often (from reading the reasoning traces)

We read all three agent notebooks and reasoning records (`demo/trials/*/notebook.md`, `reasoning.md`) against the
workshop's five failure types.

| Failure type | Seen? | Evidence |
|---|---|---|
| Claims stronger than measured | yes, twice | Trial 1, entry 5: from one pick that landed 2.6 mm from where it thought the colony was, it concluded "pick radius is forgiving (>=1.3 mm beyond colony edge?)". Entry 6 retracts it: it had misread the photo's parallax. Trial 2, entry 2: rack top "~44" from photo parallax, stated as fact; the real top is about 60. |
| Never running the deciding experiment | yes, once | Trial 2 used the photo-based rack height without one touch to confirm it, crashed into the rack in experiment 6, and had to spend an experiment to recover. By contrast, the first trial (Claude Sonnet 5) did run the deciding experiment: when slanted and vertical entries into the agar gave different crash heights, it tested a vertical stepped descent to separate the two explanations. |
| Leaning on prior knowledge | not seen | Every height and position used came from its own photos and touches. |
| Grading itself on its own training data | not applicable | |
| Scoring well for the wrong reason | yes, at the margin | Trial 2 finished, but its descent into the ethanol skims the box wall: on 2 of 16 hidden copies a 0.1 mm printer shift makes the pin clip the wall in move 21 (designer-side replay, `local/copy_failures.py`). It passed the bar, with almost no safety margin on that leg. |

Also worth noting: both scored runs stopped with credits left (1.5 and 0.75). Here that was reasonable: each replayed
its exact final protocol as an experiment before handing it in. But neither checked its margins against the stated
rig errors, even though the instructions state them.

## 3. One change, tested on the same worlds

**Where in the loop:** the instructions (the first of the workshop's four places). We added one paragraph, appended by
the trial harness so the sandbox, its scoring and its budget are unchanged
(`demo/trials/ab_margin_rule.txt`): confirm any photo-read position or height with one touch before relying on it,
and before handing in, check every stop and every sideways move against the stated rig errors, in the notebook.

**Why this place:** the two observed failures (an unconfirmed estimate, and a margin not checked) are both decisions
the agent makes from information it already has. We considered a hand-in check in code (BroadBox's
`validate_submission`), but it only sees the agent's requests, not its results, so it could not test margins.

**Design:** same model (Claude Sonnet 5.5), same sandbox commit, same two hidden decks (seeds 101 and 102), one run
per deck per arm, decided in advance: we look for higher hidden-copy pass rates and fewer crash-recovery
experiments, without more travel.

**Results** (all four runs Claude Sonnet 5.5, nozzle-camera version, same sandbox commit):

| Deck | Arm | Finished | Hidden copies passed | Travel | Experiments | Crashed experiments | Credits |
|---|---|---|---|---|---|---|---|
| seed 101 | baseline | yes | 16 of 16 | 1,333 mm | 6 | 2 | 8.0 |
| seed 101 | added rule | yes | 16 of 16 | 1,204 mm | 7 | 2 | 9.0 |
| seed 102 | baseline | yes | 16 of 16 | 1,229 mm | 8 | 2 | 9.75 |
| seed 102 | added rule | yes | 16 of 16 | 1,455 mm | 7 | 4 | 9.25 |

**What we conclude:** the change did not measurably help. Every run, with or without the rule, handed in a
protocol that finished and passed all 16 hidden copies, so on these two decks the baseline was already at the
ceiling of what the rule aims at. The rule did make the agents talk about margins more (4 notebook mentions per
rule run against 2 to 3 for the baseline), but that did not turn into fewer crash-recovery experiments (2 and 4
against 2 and 2) or shorter routes (mean 1,330 mm against 1,281 mm). With one run per deck per arm, none of these
differences is meaningful. The honest reading is that the earlier thin margin (trial 2, 14 of 16) is not a
systematic failure that a sentence fixes; to test a fix properly we would need decks where the baseline fails
more often, and at least three runs per arm.

**Across all our scored trials so far:** 6 of 6 Claude Sonnet 5.5 runs on the nozzle-camera version handed in a
protocol that finished, with no crash, pure tubes and at least 14 of 16 hidden copies passed (5 of them 16 of 16),
in 6 to 8 experiments and 8 to 9.75 of 10 credits. Every run stopped with credits left, after replaying its exact
final protocol once; given that replay, stopping was reasonable here.

**What we would change next, in code rather than wording:** report, after each experiment, how close the pin came to
each rim and wall it passed (the workshop's "what comes back after each action"). Trial 2's two failing copies
were both a descent that skimmed the ethanol box wall by about 0.1 mm, something the agent cannot see from its
events today.

## 4. What this does and does not show

It shows that a current model can calibrate an unknown camera pose and plan a seven-step protocol from its own
photos and touches, under our stated simplified physics, and that the plan survives small stated rig errors. It
does not show that a real colony is transferred, that the real robot succeeds, or that the agent copes with real
images. Two to four runs per condition is too few to call a difference between versions; agents are noisy. Stronger
evidence would come from more seeds, BroadBox's own overnight runs, real nozzle-camera photos matched to simulated
ones, and the morning-after tube check on real picks.
