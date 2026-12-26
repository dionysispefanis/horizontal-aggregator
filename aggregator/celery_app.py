import os
from celery import Celery
from celery.schedules import crontab
from dotenv import load_dotenv

from aggregator.connectors import CONNECTORS

load_dotenv()

# Redis address: set by Docker Compose inside containers
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

# The Celery app: Redis is the queue, tasks live in aggregator.tasks
app = Celery("aggregator", broker=REDIS_URL, include=["aggregator.tasks"])

# Send etl.* tasks to the etl queue and ml.* tasks to the ml queue
app.conf.task_routes = {"etl.*": {"queue": "etl"}, "ml.*": {"queue": "ml"}}

# Beat schedule: a partial sync of every source, once a day at 03:00 UTC
app.conf.beat_schedule = {
    f"sync-{name}-daily": {
        "task": "etl.sync_source",
        "schedule": crontab(hour=3, minute=0),
        "args": (name, False),
    }
    for name in CONNECTORS
}
