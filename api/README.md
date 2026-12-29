# API

REST API of the Horizontal Aggregator, built with FastAPI. It reads the unified
profiles from PostgreSQL and serves them to the React UI. The ML results
(`similar_profiles`, `cluster_assignments`) are only read from their tables:
no Spark job runs while a request is being served.

Interactive documentation (OpenAPI / Swagger): http://127.0.0.1:8000/docs

## Run it locally

Run these from the root of the repository (Windows PowerShell).

1. Start the database (the `.env` file must exist, see the main README):

```
docker compose up -d db
```

2. Create a virtual environment and install the packages (Python 3.11):

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r api/requirements.txt
```

3. Start the server:

```
uvicorn api.main:app --reload
```

The database must already contain profiles (run a sync, see the main README).

## Settings

Read from the `.env` file in the repository root.

| Variable | Meaning | Default |
|---|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Database login | none (required) |
| `DB_HOST` | Database host | `localhost` |
| `DB_PORT` | Database port, same as `POSTGRES_PORT` | `5433` |

## Endpoints

| Method and path | Purpose |
|---|---|
| `GET /health` | Liveness check |
| `GET /profiles` | List profiles: pagination, filters, search, sorting |
| `GET /profiles/{id}` | One profile with its cluster; 404 if it does not exist |
| `GET /profiles/{id}/similar` | Up to 10 similar profiles, best first (empty list until the ML job has run); 404 if the profile does not exist |
| `GET /filters` | Values for the filter dropdowns (types, sources, industries) |
| `GET /stats` | Counts per source, type, industry and region (for the Analytics page) |

Parameters of `GET /profiles`:

| Parameter | Meaning |
|---|---|
| `page`, `page_size` | Page number (from 1) and size (1 to 100, default 20) |
| `profile_type` | `sme`, `young_entrepreneur` or `freelancer` |
| `source` | Source name, e.g. `cordis` |
| `industry` | Exact industry |
| `region` | Part of the region text (case-insensitive) |
| `skill` | One skill (case-insensitive, exact) |
| `q` | Search text (2 to 100 characters) in name, description, skills and services |
| `sort` | `id` (default), `name` or `recent` |

## Privacy

Profiles marked as anonymous (`attributes.anonymous = true`: Resume Atlas and
Hacker News freelancers) never return their description or snippet. The API
only tells the UI that the profile is anonymous (`anonymous: true`).

## Code layout

| File | Role |
|---|---|
| `main.py` | Endpoints, parameter validation, CORS (the Vite dev server only, GET only) |
| `repository.py` | All SQL. Values are always passed as parameters; sorting comes from a fixed list |
| `schemas.py` | Response models (pydantic), used for the OpenAPI documentation |
| `db.py` | Database connection (one per request) |