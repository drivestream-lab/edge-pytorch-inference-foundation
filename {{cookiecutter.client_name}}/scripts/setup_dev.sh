#!/usr/bin/env bash
set -euo pipefail
PY=""
for candidate in python3.11 python3.12 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then
    PY="$candidate"
    break
  fi
done
if [[ -z "$PY" ]]; then
  echo "[ERROR] Need python3.11+ on PATH" >&2
  exit 1
fi
"$PY" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -U pip poetry
poetry env use "$(pwd)/.venv/bin/python"
poetry install --with dev
echo "[OK] Dev environment ready ($PY)"
