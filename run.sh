#!/usr/bin/env bash
set -euo pipefail

if [ -d .venv ] && [ -f .venv/bin/activate ]; then
  . .venv/bin/activate
else
  echo "No .venv present — continuing without virtualenv"
fi

export FLASK_APP=app/app.py
python - <<'PY'
from app.app import create_app
create_app()
PY
