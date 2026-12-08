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

If port 5432 is not available, set `POSTGRES_PORT=5433` in `.env`.