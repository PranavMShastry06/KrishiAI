#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./mac_env.sh
exec .venv/bin/python demo_launcher.py start
