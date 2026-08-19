# Federal Benefits Data & AI Quality Platform (Reference)

Phase 1: Repository scaffold, backend API, and PostgreSQL integration.

This Phase 1 deliverable includes:

- FastAPI backend (backend/app)
- SQLAlchemy models for Claimant and Claim
- Pydantic schemas and basic CRUD
- Dockerfile for backend and docker-compose with Postgres
- Seed script to generate synthetic claimants
- Basic pytest-based unit tests using SQLite for fast local runs
- .env.example

Quick start (local dev without Docker):

1. Create a Python venv and install dependencies:

   python -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.txt

2. Run unit tests (uses SQLite in-memory/test file):

   pip install pytest
   pytest -q

3. Run the FastAPI app locally:

   export DATABASE_URL=sqlite:///./dev.db
   uvicorn backend.app.main:app --reload --port 8000

4. Use the API at http://localhost:8000/docs

Quick start (with Docker Compose):

1. Copy .env.example to .env and adjust if needed
2. docker compose up --build
3. API will be available at http://localhost:8000

What remains for Phase 2:

- Frontend (React/Vite)
- Full Alembic migrations and seed data scaling CLI
- Playwright test framework
- Databricks/PySpark medallion scaffolding
- Data-quality framework and ML components

See docs/ for follow-up docs (to be added in Phase 2+).
