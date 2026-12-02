BroadBox overnight runs: what is in this folder

Each subfolder is one agent run on your sandbox, named by the variant and the agent configuration. The same runs and
their scores are listed in your team's Google Doc. Each subfolder holds two plain-text files:

notebook.md
  The agent's own notebook, written as it worked: what it tried, what it concluded and why. It is the agent's
  account of its run, so check its claims against the experiment log.

experiments.jsonl
  Every experiment the agent ran on your sandbox, in order, one JSON object per line: "experiment" (its number),
  "at" (when it ran), "request" (what the agent asked your sandbox for), "rationale" (the reason the agent gave),
  "cost" (the experiment credits charged) and "report" (what your sandbox returned). This is the record of what
  actually happened.

A run that a model's safety filter stopped may have little or nothing in either file. Full transcripts are with the
organizers; ask us for any of them.
