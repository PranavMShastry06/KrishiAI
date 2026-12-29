#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./mac_env.sh
exec .venv/bin/python delivery.py deploy
