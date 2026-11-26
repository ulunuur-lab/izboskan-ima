#!/usr/bin/env bash
# Runs on the server after new code arrives in /opt/school/app.
set -euo pipefail
cd /opt/school/app
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
set -a; . ./.env; set +a
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput -v 0
chown -R school:school /opt/school
systemctl restart school
echo "School site updated."
