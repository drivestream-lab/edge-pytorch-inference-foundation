#!/usr/bin/env bash
set -euo pipefail
python3.11 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -U pip poetry
poetry env use "$(pwd)/.venv/bin/python"
poetry install --with dev
echo "[OK] Dev environment ready"
