#!/usr/bin/env bash
# One-command deploy to a Linux server over SSH.
#
#   ./deploy.sh user@SERVER_IP                     # plain http on port 80
#   ./deploy.sh user@SERVER_IP survey.example.com  # HTTPS via Caddy
#
# Or, on the server itself, from the project folder:
#   ./deploy.sh --server                           # plain http on port 80
#   ./deploy.sh --server survey.example.com        # HTTPS via Caddy
#
# Run it again to update: the code is replaced, .env and responses are kept.
# For HTTPS the domain's DNS A record must already point at the server.
set -euo pipefail

APP_DIR='~/365-survey'   # on the server; expanded there

# ---------------------------------------------------------------- server side
if [[ "${1:-}" == "--remote" || "${1:-}" == "--server" ]]; then
  DOMAIN="${2:-}"
  HOST="${3:-}"
  cd "$(dirname "$0")"
  if [[ -z "$HOST" ]]; then
    # Run directly on the server: find its public IP, else its first local one.
    HOST=$(curl -fsS --max-time 5 https://api.ipify.org 2>/dev/null || hostname -I | awk '{print $1}')
  fi

  SUDO=""
  [[ $(id -u) -ne 0 ]] && SUDO="sudo"

  if ! command -v docker >/dev/null 2>&1; then
    echo "==> Installing Docker"
    curl -fsSL https://get.docker.com | $SUDO sh
  fi
  if ! $SUDO docker compose version >/dev/null 2>&1; then
    echo "!! Docker is installed but 'docker compose' is missing. Install the compose plugin." >&2
    exit 1
  fi

  secret() { head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n'; }
  set_env() {  # set_env KEY VALUE: replace the line, or append it
    if grep -q "^$1=" .env; then sed -i "s|^$1=.*|$1=$2|" .env; else echo "$1=$2" >> .env; fi
  }

  if [[ ! -f .env ]]; then
    echo "==> Creating .env with new secrets"
    umask 077
    cat > .env <<EOF
DJANGO_SECRET_KEY=$(secret)
SURVEY_EMAIL_PEPPER=$(secret)
POSTGRES_PASSWORD=$(secret)
EOF
  fi

  if [[ -n "$DOMAIN" ]]; then
    set_env SITE_DOMAIN "$DOMAIN"
    set_env DJANGO_SECURE_COOKIES true
    set_env WEB_BIND 127.0.0.1
    set_env WEB_PORT 8000
    COMPOSE=($SUDO docker compose -f docker-compose.yml -f docker-compose.prod.yml)
    URL="https://$DOMAIN"
    PORTS=(80 443)
  else
    # No domain: serve plain http straight from gunicorn on port 80.
    set_env DJANGO_SECURE_COOKIES false
    set_env WEB_BIND 0.0.0.0
    set_env WEB_PORT 80
    set_env DJANGO_ALLOWED_HOSTS "$HOST"
    set_env DJANGO_CSRF_TRUSTED_ORIGINS "http://$HOST"
    # Stop Caddy if an earlier deploy used a domain.
    $SUDO docker compose -f docker-compose.yml -f docker-compose.prod.yml rm -sf caddy >/dev/null 2>&1 || true
    COMPOSE=($SUDO docker compose)
    URL="http://$HOST"
    PORTS=(80)
  fi

  if command -v ufw >/dev/null 2>&1 && $SUDO ufw status | grep -q "Status: active"; then
    for p in "${PORTS[@]}"; do $SUDO ufw allow "$p/tcp" >/dev/null; done
    [[ -n "$DOMAIN" ]] && $SUDO ufw allow 443/udp >/dev/null
  fi

  echo "==> Building and starting"
  "${COMPOSE[@]}" up -d --build --remove-orphans

  echo "==> Waiting for the app"
  ok=""
  for _ in $(seq 1 40); do
    if "${COMPOSE[@]}" exec -T web python -c \
        "import urllib.request as u; u.urlopen('http://localhost:8000/', timeout=4)" >/dev/null 2>&1; then
      ok=1; break
    fi
    sleep 3
  done
  if [[ -z "$ok" ]]; then
    echo "!! The app did not come up. Recent logs:" >&2
    "${COMPOSE[@]}" logs --tail 60 web >&2
    exit 1
  fi

  has_admin=$("${COMPOSE[@]}" exec -T web python manage.py shell -c \
    "from django.contrib.auth import get_user_model as g; print(g().objects.filter(is_superuser=True).exists())" | tail -n1)
  if [[ "$has_admin" != "True" ]]; then
    echo "==> No admin user yet. Create one now:"
    "${COMPOSE[@]}" exec web python manage.py createsuperuser
  fi

  "${COMPOSE[@]}" image prune -f >/dev/null 2>&1 || true
  echo
  echo "Done. Survey: $URL   Admin: $URL/admin/"
  exit 0
fi

# ---------------------------------------------------------------- local side
if [[ $# -lt 1 ]]; then
  sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
fi
TARGET="$1"
DOMAIN="${2:-}"
HOST="${TARGET#*@}"

cd "$(dirname "$0")"
ARCHIVE="$(mktemp -d)/365-survey.tar.gz"
trap 'rm -rf "$(dirname "$ARCHIVE")"' EXIT

echo "==> Packing project"
tar --exclude=.git --exclude=.env --exclude=.venv --exclude=venv --exclude=.claude \
    --exclude='__pycache__' --exclude='*.pyc' --exclude='*.sqlite3*' \
    --exclude=staticfiles --exclude='*.docx' \
    -czf "$ARCHIVE" .

echo "==> Copying to $TARGET"
scp "$ARCHIVE" "$TARGET:~/365-survey.tar.gz"

echo "==> Deploying on $TARGET"
# Replace the code but keep .env; then run this script's server side.
ssh -t "$TARGET" "mkdir -p $APP_DIR && cd $APP_DIR \
  && find . -mindepth 1 -maxdepth 1 ! -name .env -exec rm -rf {} + \
  && tar -xzf ~/365-survey.tar.gz && rm ~/365-survey.tar.gz \
  && bash ./deploy.sh --remote '$DOMAIN' '$HOST'"
