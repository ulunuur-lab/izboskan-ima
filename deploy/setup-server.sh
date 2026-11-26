#!/usr/bin/env bash
# One-time setup on an Ubuntu 24.04 server. Run as root:
#   bash setup-server.sh example.uz
# Installs nginx, creates the "school" user and folders, gets a free HTTPS
# certificate, and starts the site. Safe to run again.
set -euo pipefail
DOMAIN="${1:?usage: setup-server.sh <domain>}"

apt-get update -y
apt-get install -y python3-venv nginx certbot python3-certbot-nginx git sqlite3

id school >/dev/null 2>&1 || useradd --system --home /opt/school --shell /usr/sbin/nologin school
mkdir -p /opt/school/app /opt/school/data/media /opt/school/backups

if [ ! -f /opt/school/app/.env ]; then
  cp /opt/school/app/.env.example /opt/school/app/.env
  KEY=$(python3 -c 'import secrets;print(secrets.token_urlsafe(50))')
  sed -i "s|^SECRET_KEY=.*|SECRET_KEY=$KEY|; s|example.uz|$DOMAIN|g" /opt/school/app/.env
fi

sed "s/example.uz/$DOMAIN/g" /opt/school/app/deploy/nginx.conf > /etc/nginx/sites-available/school
ln -sf /etc/nginx/sites-available/school /etc/nginx/sites-enabled/school
nginx -t && systemctl reload nginx

cp /opt/school/app/deploy/school.service /etc/systemd/system/school.service
systemctl daemon-reload
systemctl enable school

# Daily database + photos backup at 03:30, kept 60 days.
cat > /etc/cron.d/school-backup <<CRON
30 3 * * * root sqlite3 /opt/school/data/db.sqlite3 ".backup /opt/school/backups/db-\$(date +\%F).sqlite3" && tar czf /opt/school/backups/media-\$(date +\%F).tgz -C /opt/school/data media && find /opt/school/backups -mtime +60 -delete
CRON

bash /opt/school/app/deploy/update.sh
certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos --register-unsafely-without-email --redirect || \
  echo "HTTPS not set up yet: point the domain's DNS to this server, then run: certbot --nginx -d $DOMAIN -d www.$DOMAIN"
echo "Done. Create the admin login with:"
echo "  sudo -u school bash -c 'cd /opt/school/app && .venv/bin/python manage.py createsuperuser'"
