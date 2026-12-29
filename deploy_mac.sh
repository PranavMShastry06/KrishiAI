#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./mac_env.sh
python=python3.11
[[ ! -x .venv/bin/python ]] || python=.venv/bin/python
case "$*" in
  "") exec "$python" delivery.py deploy ;;
  --field) exec "$python" delivery.py deploy-field ;;
  *) echo "Usage: ./deploy_mac.sh [--field]" >&2; exit 2 ;;
esac
