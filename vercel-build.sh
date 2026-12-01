#!/usr/bin/env bash
# Build the site on Vercel. Tries several ways to get the two Python libraries,
# because build machines differ (some refuse a plain "pip install").
PY="$(command -v python3 || command -v python)"
echo "Using $PY ($($PY --version 2>&1))"
if $PY -m venv /tmp/sitevenv 2>/dev/null && /tmp/sitevenv/bin/python -m pip install -q -r requirements.txt; then
  exec /tmp/sitevenv/bin/python build.py
fi
$PY -m pip install -q --user -r requirements.txt \
  || $PY -m pip install -q --break-system-packages -r requirements.txt \
  || $PY -m pip install -q -r requirements.txt
exec $PY build.py
