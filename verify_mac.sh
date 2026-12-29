#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./mac_env.sh
.venv/bin/python -m pip check
.venv/bin/python -m ml.verify_migration
.venv/bin/python -m unittest discover -s tests
cd mobile
flutter pub get
flutter analyze
flutter test
