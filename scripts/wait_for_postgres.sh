#!/usr/bin/env bash
# Usage: wait_for_postgres.sh <host> <port> <user>
set -euo pipefail
HOST=${1:-localhost}
PORT=${2:-5432}
USER=${3:-postgres}

ATTEMPTS=0
until PGPASSWORD=${PGPASSWORD:-} pg_isready -h "$HOST" -p "$PORT" -U "$USER" >/dev/null 2>&1; do
  ATTEMPTS=$((ATTEMPTS+1))
  if [[ $ATTEMPTS -gt 60 ]]; then
    echo "Postgres not ready after $ATTEMPTS attempts"
    exit 1
  fi
  echo "Waiting for Postgres at $HOST:$PORT (attempt $ATTEMPTS)"
  sleep 1
done

echo "Postgres is ready at $HOST:$PORT"
