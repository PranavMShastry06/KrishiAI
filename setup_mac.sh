#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./mac_env.sh
mkdir -p artifacts
[[ -x .venv/bin/python ]] || python3.11 -m venv .venv
.venv/bin/python -c 'import sys; assert sys.version_info[:2] == (3, 11)'
sed 's/+cpu//' requirements.txt | .venv/bin/python -m pip install -r /dev/stdin onnx==1.24.0 onnxruntime==1.32.0
.venv/bin/python -m pip check
.venv/bin/python demo_launcher.py setup
if [[ -f mobile/pubspec.yaml ]]; then
    (cd mobile && flutter pub get)
fi
