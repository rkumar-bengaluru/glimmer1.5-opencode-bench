#!/usr/bin/env bash
# Run Terminal-Bench 2.0 tasks with Freehand and Muse Glimmer 1.5 on OpenRouter: run.sh's twin, same tasks, same
# model, same provider pin and settings (config/freehand-glimmer.json), only the agent differs.
#   ./run-freehand.sh <run-dir> <task>...            e.g.  ./run-freehand.sh runs/try-freehand fix-git
#   ./run-freehand.sh <run-dir> --from <tasks.txt>
# Needs: OPENROUTER_KEY in .env or the environment; the tasks (setup/get-tasks.sh); Freehand built once
# (setup/build-freehand.sh). Run scripts/scrub.py on a run before committing it.
set -euo pipefail
cd "$(dirname "$0")"
[[ $# -ge 2 ]] || { sed -n '2,5p' "$0"; exit 1; }
O=$1; shift
TASKS=()
if [[ $1 == --from ]]; then while read -r t; do TASKS+=("$t"); done < <(grep -v '^#' "$2" | grep .); else TASKS=("$@"); fi
[[ -f .env ]] && { set -a; source .env; set +a; }
: "${OPENROUTER_KEY:?set OPENROUTER_KEY in .env or the environment}"
V=$(grep -oE '^FREEHAND_VERSION=[^ ]+' versions.env | cut -d= -f2)
C=${AGENT_CACHE:-$HOME/.cache/harbor-agents}/freehand-$V
[[ -d $C ]] || { echo "missing $C: run setup/build-freehand.sh" >&2; exit 1; }
I=(); for t in "${TASKS[@]}"; do I+=(-i "$t"); done
mkdir -p "$O"; [[ -f $O/versions.env ]] || cp versions.env "$O/versions.env"
PYTHONPATH=$PWD${PYTHONPATH:+:$PYTHONPATH} LITELLM_LOCAL_MODEL_COST_MAP=True \
  harbor run -y -q -n "${CONCURRENCY:-1}" -p "${TASKS_DIR:-$HOME/.harbor-data/terminal-bench}" \
  -o "$O" "${I[@]}" --job-name "${JOB:-freehand}" \
  -a agents.freehand_agent:Freehand -m openrouter/meta/muse-glimmer-1.5 --ae OPENROUTER_KEY="$OPENROUTER_KEY" \
  --mounts-json "[{\"type\":\"bind\",\"source\":\"$C\",\"target\":\"/opt/freehand\",\"read_only\":true}]"
