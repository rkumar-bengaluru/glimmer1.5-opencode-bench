#!/usr/bin/env bash
# Download Terminal-Bench 2.0's 89 tasks into ~/.harbor-data/terminal-bench (or $TASKS_ROOT/terminal-bench).
set -euo pipefail
harbor dataset download terminal-bench@2.0 -o "${TASKS_ROOT:-$HOME/.harbor-data}"
