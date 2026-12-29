#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./mac_env.sh
if [[ -f SHA256SUMS.txt ]]; then
    python=python3.11
    [[ ! -x .venv/bin/python ]] || python=.venv/bin/python
    exec "$python" delivery.py verify
fi
.venv/bin/python -m pip check
.venv/bin/python -m ml.verify_migration
.venv/bin/python -m ml.verify_pixels
.venv/bin/python -m ml.verify_decisions
.venv/bin/python -m unittest discover -s tests
cd mobile
flutter pub get
flutter analyze
flutter test
