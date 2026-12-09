# What the published BroadBox example sandboxes look like

Read from sandboxes.broadinstitute.org on 2026-12-02 (the index, the four example pages, and the Hackathon,
Schedule, Approach and Build pages), plus the starter repository's GUIDE.md and review rubrics. The day-1 slides
(images only) and two Google Docs (sign-in required) could not be read.

## The four examples

- **MelanomaBox (wet).** Which three-drug combination most reduces LOXIMVI melanoma viability after 72 hours? One
  proposal per task per round, with a hypothesis and notebook; ranked by measured viability against vehicle.
- **MPRAbox (damp).** Can an AI design a compact DNA library (50,000 sequences of 200 bp) that teaches a model
  regulatory grammar? A model trained on the library is tested on 14 hidden sets; mean Pearson r. Stated human
  reference: the best of 14 human strategies reached r = 0.763.
- **GRNBox (dry).** Reconstruct an unfamiliar regulatory network by clamping genes. Three hidden worlds per round
  (64, 26 and 61 genes), a tight credit budget (World 1: 28 credits, six calls), genes that can never be clamped,
  reserved conditions the agent must predict but cannot run, measurement noise. Scored by mean correlation with
  the hidden truth across worlds.
- **CodonBox (dry).** Discover the rules of an unfamiliar world from 500 fitness queries in each of eight worlds;
  the score is a blinded review of the notebook ("The number is easy to push up; explaining it is the test").

## What the strongest ones share

- A hidden ground truth, so what the agent discovered can be measured exactly.
- Several worlds per round, scored as a mean, so one lucky world does not decide it.
- Held-out cases or staged answers (stage 1 must not leak what stage 2 tests).
- A budget that forces real choices (the reviewer fails a sandbox whose budget covers every possible request).
- Realistic noise and confounds.
- A stated human or reference score, and named shortcut strategies that should score badly.
- The agent's notebook as the central object (question, experiment, observation, interpretation, theory, what
  changed, next; predictions written before experiments).
- Polish: a picture of the setup, a numbered "How it works", a "Key facts" table, and explanations for both
  biologists and machine-learning people.

## Judging and Day 2

- Day 2, "Build the agent", runs 8:30 AM to 1:30 PM: deploy agents in the same environment and evaluate what they
  discover. No prize rubric was found on the readable pages.
- The hackathon report should answer: does the sandbox run safely and as specified; what would good performance
  establish scientifically; what would it not establish, and what evidence would strengthen it.
- The AI reviewer asks 17 fixed questions (V1 to V17), advisory only. Most relevant to us: no leaks of hidden values
  (V5, V6), the budget must make choices matter (V8), shortcut and reference strategies must behave as labelled and
  use only public information (V10), a dry system must state its assumptions and biological relevance (V16), and
  all variants must ask the same question (V17).

## Ideas for our colony picker

1. Several deck worlds of different difficulty with hidden calibration (camera offset, turn, lens), scored as a mean.
2. Make the camera budget bite (a price per photo or per experiment), with realistic camera noise.
3. A held-out stage: submit the camera calibration first, scored by predicting where reserved targets land.
4. Named shortcuts with their scores ("assume no camera offset", "one photo, no calibration", "typical layout").
5. A one-picture setup diagram, a "How it works" list, a key-facts table, and a published example run.
