FROM python:3.11-slim

WORKDIR /workspace

# Install system dependencies for Postgres client and Java (for allure if needed)
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
       build-essential \
       libpq-dev \
       curl \
       unzip \
       openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*

# Copy only requirements first for layer caching
COPY backend/requirements.txt /workspace/backend/requirements.txt
RUN pip install --upgrade pip setuptools wheel \
    && pip install -r /workspace/backend/requirements.txt

# Copy repo
COPY . /workspace

# Ensure test runner script is executable
RUN chmod +x /workspace/scripts/run_tests.sh /workspace/scripts/wait_for_postgres.sh /workspace/scripts/run_tests_in_container.sh || true

WORKDIR /workspace

# Default: run unit tests and emit allure results
ENTRYPOINT ["/workspace/scripts/run_tests_in_container.sh"]
