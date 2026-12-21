#!/usr/bin/env bash
# Build opencode once for x86_64 Linux, exactly as Harbor's opencode-v2 agent installs it (nvm 0.40.2, Node 22,
# npm --prefix ~/.harbor/agents/opencode-v2), into a host folder that run.sh mounts read-only into every task
# container. Harbor then finds the pinned version installed and skips its ~3.5-minute install in every trial.
# Usage: setup/build-opencode.sh [version]   (default: OPENCODE_VERSION from versions.env)
set -euo pipefail
cd "$(dirname "$0")/.."
V=${1:-$(grep -oE '^OPENCODE_VERSION=[^ ]+' versions.env | cut -d= -f2)}
OUT=${AGENT_CACHE:-$HOME/.cache/harbor-agents}/opencode-$V
rm -rf "$OUT"; mkdir -p "$OUT/nvm" "$OUT/opencode-v2"
docker run --rm --platform linux/amd64 -v "$OUT/nvm:/root/.nvm" -v "$OUT/opencode-v2:/root/.harbor/agents/opencode-v2" \
  debian:bookworm-slim bash -c "
    apt-get update -qq && apt-get install -y -qq curl ca-certificates >/dev/null &&
    curl -so- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.2/install.sh | env -u NODE_VERSION bash >/dev/null &&
    export NVM_DIR=/root/.nvm && . \$NVM_DIR/nvm.sh && nvm install 22 >/dev/null && nvm alias default 22 >/dev/null &&
    npm install --prefix /root/.harbor/agents/opencode-v2 --no-audit --no-fund @opencode/cli@$V >/dev/null &&
    /root/.harbor/agents/opencode-v2/node_modules/.bin/opencode --version"
echo "built $OUT"
