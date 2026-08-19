#!/usr/bin/env bash
set -euo pipefail

# Single-command test runner for Phase 1 unit tests
# Usage:
#   ./scripts/run_tests.sh        # creates .venv, installs deps, runs pytest
#   SKIP_INSTALL=1 ./scripts/run_tests.sh   # skip installing packages
#   ./scripts/run_tests.sh --integration   # run integration tests (requires docker-compose)

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$ROOT_DIR/.venv"
PYTHON_BIN="$VENV_DIR/bin/python"
PIP_BIN="$VENV_DIR/bin/pip"

INTEGRATION=0
for arg in "$@"; do
  if [[ "$arg" == "--integration" ]]; then
    INTEGRATION=1
  fi
done

if [[ "$INTEGRATION" -eq 1 ]]; then
  echo "Running integration tests (docker-compose required)"
  # Bring up docker compose services
  docker compose up --build -d
  # Wait for db to be ready (simple sleep, can be improved)
  echo "Waiting for services to initialize..."
  # Wait for Postgres to be ready
  ATTEMPTS=0
  until docker compose exec -T db pg_isready -U postgres >/dev/null 2>&1; do
    ATTEMPTS=$((ATTEMPTS+1))
    if [[ $ATTEMPTS -gt 30 ]]; then
      echo "Postgres did not become ready after $ATTEMPTS attempts"
      docker compose logs db --tail=100
      docker compose down
      exit 1
    fi
    echo "Waiting for Postgres (attempt $ATTEMPTS)..."
    sleep 2
  done

  echo "Postgres is ready. Seeding a small dataset..."
  docker compose exec backend /bin/sh -c "python3 scripts/seed.py --claimants 100"
  echo "Running pytest inside backend container"
  docker compose exec backend /bin/sh -c "pytest tests/backend -q --junitxml=/tmp/junit-integration.xml"
  EXIT_CODE=$?
  # copy junit xml from container to host if possible
  docker compose exec -T backend sh -c "cat /tmp/junit-integration.xml" > /tmp/junit-integration.xml || true
  docker compose down
  exit $EXIT_CODE
fi

# Unit test path
TEST_PATH="tests/backend"

# Create venv if missing
if [[ ! -d "$VENV_DIR" ]]; then
  echo "Creating virtual environment at $VENV_DIR"
  python3 -m venv "$VENV_DIR"
fi

# Activate venv by referencing the python/pip directly
if [[ -n "${SKIP_INSTALL-}" ]]; then
  echo "SKIP_INSTALL is set; skipping pip installs"
else
  echo "Installing Python dependencies into virtualenv"
  "$PIP_BIN" install --upgrade pip setuptools wheel
  "$PIP_BIN" install -r "$ROOT_DIR/backend/requirements.txt"
  "$PIP_BIN" install pytest
fi

# Run pytest
echo "Running unit tests: pytest $TEST_PATH"
"$PYTHON_BIN" -m pytest "$TEST_PATH" -q
EXIT_CODE=$?
if [[ $EXIT_CODE -ne 0 ]]; then
  echo "Tests failed with exit code $EXIT_CODE"
else
  echo "All tests passed"
fi
exit $EXIT_CODE
