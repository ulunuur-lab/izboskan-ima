#!/usr/bin/env bash
# Copy the code to the server and update it:
#   bash deploy/deploy.sh <server-ip> [ssh-key]
set -euo pipefail
HOST="${1:?usage: deploy.sh <server-ip> [ssh-key]}"
KEY="${2:-$HOME/.ssh/id_ed25519}"
cd "$(dirname "$0")/.."
rsync -az --delete -e "ssh -i $KEY" \
  --exclude .git --exclude .venv --exclude .env --exclude db.sqlite3 --exclude media --exclude staticfiles --exclude __pycache__ \
  ./ "root@$HOST:/opt/school/app/"
ssh -i "$KEY" "root@$HOST" "bash /opt/school/app/deploy/update.sh"
