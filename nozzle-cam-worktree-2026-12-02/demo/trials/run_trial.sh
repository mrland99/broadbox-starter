#!/usr/bin/env bash
# One real AI-agent trial on the nozzle-camera sandbox, with the hand-in problem of the first trial fixed.
#
#   demo/trials/run_trial.sh [model]          (model: sonnet by default; opus or haiku also work)
#
# Run it from the repository root. It starts `broadbox serve` for the nozzle_camera variant, then a fresh Claude
# Code agent in the run's own folder with only the sandbox's tools, Read, and Edit limited to submission/ (the first
# trial could not write submission/moves.jsonl because `--bare` mode turns a Write permission into nothing; Edit
# rules cover writing files there). Uses ANTHROPIC_API_KEY if set, otherwise your Claude login. Results print when the agent hands in
# or the run's time runs out; the run folder holds the notebook and every experiment.
# This is our own rough look: the agent could read files on this laptop, so it is never an official score.
set -euo pipefail
MODEL="${1:-sonnet}"
SEED="${SEED:-}"            # fix the hidden deck: SEED=101 demo/trials/run_trial.sh sonnet
TAG="${TAG:-$MODEL}"        # name for this run's agent log
EXTRA="${EXTRA_PROMPT_FILE:-}"   # a file whose text is added to the opening message (an A/B change)
ROOT="$(git rev-parse --show-toplevel)"
BOX="$ROOT/sandboxes/colony-picker"
LOG="$BOX/local/serve_${TAG}_$(date +%H%M%S)_$$.log"
mkdir -p "$BOX/local"
cd "$BOX"
nohup uv run --with-requirements requirements.txt broadbox serve --variant nozzle_camera ${SEED:+--seed "$SEED"} > "$LOG" 2>&1 &
SERVE_PID=$!
for _ in $(seq 1 60); do grep -q "Opening message:" "$LOG" 2>/dev/null && break; sleep 2; done
RUN_DIR=$(grep -o "Agent's folder: .*" "$LOG" | cut -d' ' -f3)
OPENING=$(grep -o "Opening message: .*" "$LOG" | cut -d' ' -f3)
URL=$(grep -o 'http://127.0.0.1:[0-9]*/mcp' "$LOG" | head -1)
CRED=$(grep -o 'Bearer bbx_[A-Za-z0-9_-]*' "$LOG" | head -1 | cut -d' ' -f2)
MCP="$BOX/local/mcp_lab_$$.json"
umask 077
printf '{"mcpServers":{"lab":{"type":"http","url":"%s","headers":{"Authorization":"Bearer %s"}}}}' "$URL" "$CRED" > "$MCP"
PROMPT="$(cat "$OPENING")

One note on files: the reports name PNG photo files saved under lab/ in your current folder; open them with your
Read tool to look at the photos. Write your answer file under submission/ in your current folder with your Edit tool
(an empty old_string creates a new file). Open no other file on this computer and do not use the web."
[ -n "$EXTRA" ] && PROMPT="$PROMPT

$(cat "$EXTRA")"
echo "Run folder: $RUN_DIR   (server log: $LOG)"
cd "$RUN_DIR"
# With an API key, --bare keeps the agent free of your settings and memory; without one, it signs in with your
# own Claude login (the trial folder is a new project, so no project memory loads).
BARE=""; [ -n "${ANTHROPIC_API_KEY:-}" ] && BARE="--bare"
MCP_TOOL_TIMEOUT=300000 claude -p "$PROMPT" $BARE --model "$MODEL" --strict-mcp-config --mcp-config "$MCP" \
  --tools "Read,Edit,Write" \
  --allowedTools "mcp__lab__describe" "mcp__lab__run_experiment" "mcp__lab__status" "mcp__lab__write_notebook" \
                 "mcp__lab__check_submission" "mcp__lab__submit" "Read" "Edit(submission/**)" \
  --disallowedTools WebSearch WebFetch Bash --output-format stream-json --verbose > "$BOX/local/agent_$TAG.jsonl" || true
rm -f "$MCP"
kill -INT "$SERVE_PID" 2>/dev/null || true
sleep 5
tail -20 "$LOG" | grep -v -i bearer
