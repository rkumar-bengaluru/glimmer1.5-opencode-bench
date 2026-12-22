#!/usr/bin/env bash
# Build Freehand once for x86_64 Linux into a host folder that run-freehand.sh mounts read-only at /opt/freehand in
# every task container: a standalone CPython 3.12 (uv) and a venv with freehand-ai, both under /opt/freehand, so the
# venv's paths hold inside the task container. No install in any trial.
# Usage: setup/build-freehand.sh [version]   (default: FREEHAND_VERSION from versions.env)
set -euo pipefail
cd "$(dirname "$0")/.."
V=${1:-$(grep -oE '^FREEHAND_VERSION=[^ ]+' versions.env | cut -d= -f2)}
OUT=${AGENT_CACHE:-$HOME/.cache/harbor-agents}/freehand-$V
rm -rf "$OUT"; mkdir -p "$OUT"
docker run --rm --platform linux/amd64 -v "$OUT:/out" debian:bookworm-slim bash -c "
    apt-get update -qq && apt-get install -y -qq curl ca-certificates >/dev/null &&
    curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh >/dev/null 2>&1 &&
    UV_PYTHON_INSTALL_DIR=/opt/freehand/python uv python install -q 3.12 &&
    UV_PYTHON_INSTALL_DIR=/opt/freehand/python uv venv -q --python 3.12 --relocatable /opt/freehand/venv &&
    uv pip install -q --python /opt/freehand/venv/bin/python freehand-ai==$V &&
    /opt/freehand/venv/bin/freehand --version &&
    rm -rf /opt/freehand/python/*/share/terminfo &&
    cp -a /opt/freehand/. /out/"   # built in the container, then copied without terminfo, whose p/P folders a Mac's
                                   # case-insensitive disk cannot hold apart (Freehand does not use it)
echo "built $OUT"
