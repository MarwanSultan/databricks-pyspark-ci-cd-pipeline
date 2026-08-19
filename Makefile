# Makefile for common developer tasks
.PHONY: test integration-test seed venv

test:
	./scripts/run_tests.sh

integration-test:
	./scripts/run_tests.sh --integration

seed:
	python3 scripts/seed.py --claimants 1000

venv:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -r backend/requirements.txt

# Build and run tests inside a reproducible Docker image
docker-test:
	docker build -t federal-platform-test-runner -f docker/test-runner/Dockerfile .
	docker run --rm -v "$(pwd)/allure-results:/workspace/allure-results" -v "$(pwd)/junit-unit.xml:/workspace/junit-unit.xml" federal-platform-test-runner

# Convenience to run the containerized integration tests (requires docker-compose)
container-integration-test:
	docker build -t federal-platform-test-runner -f docker/test-runner/Dockerfile .
	docker compose up -d db
	./scripts/wait_for_postgres.sh localhost 5432 postgres
	docker run --rm --network host -e DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost:5432/federal_platform" federal-platform-test-runner /workspace/scripts/run_tests_in_container.sh --integration
	docker compose down
