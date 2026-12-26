# Horizontal Aggregator

A repository that collects and unifies profiles of SMEs, young entrepreneurs
and freelancers from multiple platforms.

**Status:** in development

## Tech stack

FastAPI, Celery, Redis, PostgreSQL, PySpark, React, Docker Compose

## How to run

1. Copy `.env.example` to `.env` and set a password.
2. Start the services:

```
docker compose up -d
docker compose ps
```

## Services

| Service | Purpose |
|---|---|
| `db` | PostgreSQL + pgvector |
| `redis` | Celery broker |
| `worker-etl` | Source syncs (queue `etl`) |
| `worker-ml` | ML jobs (queue `ml`) |
| `beat` | Scheduled jobs |
| `flower` | Monitoring: http://localhost:5555 |

## Ports

- Database from the host: `localhost:5433` (`POSTGRES_PORT` in `.env`)
- Database from containers: `db:5432`
- Redis: `redis:6379` (containers only)

Published ports are bound to `127.0.0.1`.

## Run a sync

```
docker compose run --rm --no-deps worker-etl python -m aggregator.enqueue yc
docker compose run --rm --no-deps worker-etl python -m aggregator.enqueue hn full
```

Sources: `cordis`, `yc`, `resume_atlas`, `hn`. Runs are logged in `sync_runs`.