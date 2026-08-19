#!/usr/bin/env bash
set -euo pipefail

# Entrypoint for the docker/test-runner image
# Runs unit tests and writes allure-results to /workspace/allure-results

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RESULTS_DIR="$ROOT_DIR/allure-results"
JUNIT_FILE="$ROOT_DIR/junit-unit.xml"

mkdir -p "$RESULTS_DIR"

echo "Running pytest inside container..."
python -m pytest tests/backend -q --alluredir="$RESULTS_DIR" --junitxml="$JUNIT_FILE"
EXIT_CODE=$?
if [[ $EXIT_CODE -ne 0 ]]; then
  echo "Tests failed with exit code $EXIT_CODE"
fi

echo "Allure results available in $RESULTS_DIR, junit xml at $JUNIT_FILE"
exit $EXIT_CODE
