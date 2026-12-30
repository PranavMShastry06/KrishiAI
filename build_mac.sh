#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./mac_env.sh
.venv/bin/python -m ml.brand_photos
.venv/bin/python -m ml.verify_migration --assets
apk=mobile/build/app/outputs/flutter-apk/app-debug.apk
bt="$ANDROID_HOME/build-tools/36.0.0"
build_variant() {
    (cd mobile && KRISHI_SIBLING="$1" flutter build apk --debug)
    .venv/bin/python -m ml.verify_migration --apk "$apk"
    "$bt/apksigner" verify "$apk"
    "$bt/aapt" dump badging "$apk" | grep -F "package: name='$2'"
}
# Build the sibling first so the standard path always ends with the primary app.
build_variant 1 in.krishi.krishi_ai.field
mkdir -p artifacts/field
cp "$apk" artifacts/field/KrishiAI-Field.apk
build_variant 0 in.krishi.krishi_ai
