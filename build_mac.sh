#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./mac_env.sh
.venv/bin/python -m ml.verify_migration --assets
(cd mobile && flutter build apk --debug)
.venv/bin/python -m ml.verify_migration --apk mobile/build/app/outputs/flutter-apk/app-debug.apk
