#!/usr/bin/env bash
# Run Terminal-Bench 2.0 tasks with opencode and Muse Glimmer 1.5 on OpenRouter.
#   ./run.sh <run-dir> <task>...            e.g.  ./run.sh runs/try fix-git
#   ./run.sh <run-dir> --from <tasks.txt>   the tasks scripts/pick.py drew
# Needs: OPENROUTER_KEY in .env or the environment; the tasks (setup/get-tasks.sh); opencode built once
# (setup/build-opencode.sh). Harbor writes the key into its result files: run scripts/scrub.py before committing.
# CONCURRENCY (default 1) sets how many tasks run at once.
set -euo pipefail
cd "$(dirname "$0")"
[[ $# -ge 2 ]] || { sed -n '2,4p' "$0"; exit 1; }
O=$1; shift
TASKS=()
if [[ $1 == --from ]]; then while read -r t; do TASKS+=("$t"); done < <(grep -v '^#' "$2" | grep .); else TASKS=("$@"); fi
[[ -f .env ]] && { set -a; source .env; set +a; }
: "${OPENROUTER_KEY:?set OPENROUTER_KEY in .env or the environment}"
V=$(grep -oE '^OPENCODE_VERSION=[^ ]+' versions.env | cut -d= -f2)
C=${AGENT_CACHE:-$HOME/.cache/harbor-agents}/opencode-$V
[[ -d $C ]] || { echo "missing $C: run setup/build-opencode.sh" >&2; exit 1; }
I=(); for t in "${TASKS[@]}"; do I+=(-i "$t"); done
mkdir -p "$O"; [[ -f $O/versions.env ]] || cp versions.env "$O/versions.env"
# LiteLLM (inside Harbor) otherwise tries to fetch a price list from GitHub on every start.
LITELLM_LOCAL_MODEL_COST_MAP=True harbor run -y -q -n "${CONCURRENCY:-1}" -p "${TASKS_DIR:-$HOME/.harbor-data/terminal-bench}" \
  -o "$O" "${I[@]}" --job-name "${JOB:-glimmer}" \
  -a opencode-v2 -m openrouter/meta/muse-glimmer-1.5 --ak version="$V" --ak "opencode_config=$(cat config/opencode-glimmer.json)" \
  --ae OPENROUTER_BASE_URL=https://openrouter.ai/api/v1 --ae OPENROUTER_KEY="$OPENROUTER_KEY" \
  --mounts-json "[{\"type\":\"bind\",\"source\":\"$C/nvm\",\"target\":\"/root/.nvm\",\"read_only\":true},
                  {\"type\":\"bind\",\"source\":\"$C/opencode-v2\",\"target\":\"/root/.harbor/agents/opencode-v2\",\"read_only\":true}]"
