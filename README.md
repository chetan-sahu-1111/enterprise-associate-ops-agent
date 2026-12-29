# Associate AI — Phase 1 local foundation

A synthetic, local-only foundation for an enterprise associate assistant. It includes PostgreSQL + pgvector, Redis, optional Langfuse, synthetic regional policy Markdown, Faker employee data, and a FastAPI mock HRIS/ITSM service.

> **Safety:** all names, employee IDs, policies, balances, and rates are fictional. Do not load real employee or company data into this development environment.

## Prerequisites

- Docker Desktop / Docker Engine with Compose v2
- Python 3.12+
- Git (recommended)

## 1. Configure and start infrastructure

```bash
cp .env.example .env
docker compose up -d postgres redis
docker compose ps
```

The PostgreSQL initialization script enables `vector` and `pg_trgm`.

Optional Langfuse UI:

```bash
docker compose --profile observability up -d
```

Open http://localhost:3000 and create a local account. Langfuse is optional in Phase 1; tracing is wired in Phase 4.

## 2. Create Python environment

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

If `.env` already exists, do not overwrite your local values.

## 3. Seed synthetic data

```bash
python scripts/seed_db.py
```

The script is safe to rerun: it upserts the fixed demo employees, replaces their generated leave balances, and inserts missing holiday/rate rows.

Demo employee IDs:
- `IND1001` — India, Pune, C1, Engineering
- `IND1002` — India, Bengaluru, C2, Human Resources
- `USA1001` — United States, Austin, C1, Engineering
- `USA1002` — United States, New York, Manager, Finance

The script also creates 20 additional Faker-generated fictional employees.

## 4. Start mock HRIS / ITSM API

```bash
uvicorn app.mock_apis:app --reload --host 0.0.0.0 --port 8001
```

Open:
- Swagger UI: http://localhost:8001/docs
- Health: http://localhost:8001/health

Example requests:

```bash
curl http://localhost:8001/api/hris/leave-balance/IND1001

curl -X POST http://localhost:8001/api/hris/apply-leave \
  -H "Content-Type: application/json" \
  -d '{"emp_id":"IND1001","leave_type":"annual","start_date":"2026-12-30","end_date":"2026-12-31","reason":"Personal time"}'

curl -X POST http://localhost:8001/api/tickets/escalate \
  -H "Content-Type: application/json" \
  -d '{"emp_id":"IND1001","category":"HR","priority":"high","summary":"Please review my policy question","transcript":"Synthetic test transcript"}'
```

## 5. Project structure

```text
associate_ai_phase1/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── mock_apis.py
├── data/
│   └── policies/
│       ├── India_Leave_Policy_2026.md
│       ├── US_Leave_Policy_2026.md
│       └── Global_Travel_Expense_Policy.md
├── infra/
│   └── postgres/init/001_extensions.sql
├── scripts/seed_db.py
├── tests/test_mock_apis.py
├── .env.example
├── .gitignore
├── docker-compose.yml
└── requirements.txt
```

## Phase 1 exit criteria

- [ ] PostgreSQL and Redis report healthy in Docker.
- [ ] `vector` extension exists in PostgreSQL.
- [ ] Seed script creates demo employees, leave balances, holidays, and travel rates.
- [ ] `GET /api/hris/leave-balance/{emp_id}` returns the correct seeded balance.
- [ ] `POST /api/hris/apply-leave` validates dates and available balance, then records a request.
- [ ] `POST /api/tickets/escalate` records a synthetic escalation ticket.
- [ ] API docs load at `/docs`.

## Important implementation notes

- The mock API intentionally has no authentication yet. JWT/RBAC belongs in Phase 5.
- The API validates leave balance and records a request, but does not yet implement a full manager-approval workflow.
- PostgreSQL has the `vector` extension enabled now; policy chunk and embedding tables arrive in Phase 2.
- LangGraph checkpoint persistence will be added when the graph is introduced in Phase 3.
- Redis is provisioned now; semantic caching and session policy arrive in Phase 2/3.
- The included Langfuse service is a local convenience profile, not a production deployment recipe. Production Langfuse requires hardened secrets, backups, TLS, and its supported dependency topology.


## Git workflow and GitHub Actions

Create a GitHub repository, then start the first phase branch:

```bash
git init
git add .
git commit -m "chore: initialize associate AI project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/associate-ai-agent.git
git push -u origin main

git switch -c phase-1-infrastructure
git push -u origin phase-1-infrastructure
```

The workflow at `.github/workflows/ci.yml` runs on pushes to branches and pull requests targeting `main`. It provisions PostgreSQL + pgvector and Redis, installs dependencies, runs Ruff, validates Compose, seeds a clean CI database, and runs pytest.

For local quality checks:

```bash
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest -q
```

When Phase 1 is complete, open a pull request from `phase-1-infrastructure` into `main`. Review the Actions checks, resolve failures, request review, and merge only after the required checks pass.

For stronger enforcement, configure GitHub branch protection / rulesets for `main`:
- Require a pull request before merging.
- Require at least one approval (if working with collaborators).
- Require the `quality-and-tests` status check.
- Require branches to be up to date before merging.
- Block force pushes and deletion of `main`.

Do not put API keys, `.env`, database passwords, or production credentials in Git. Use GitHub Actions secrets only when a later deployment workflow actually needs them.

### Phase branch lifecycle

Use one long-lived phase branch at a time. Complete work and tests there, open a PR to `main`, merge it, then create the next phase branch from the updated `main`:

```bash
git switch main
git pull
git switch -c phase-2-rag
git push -u origin phase-2-rag
```
