from aggregator.celery_app import app
from aggregator.sync import run_sync

# Runs one sync of a source on the etl queue
# On any error it retries up to 3 times, waiting about 10s, 20s, 40s
@app.task(
    name="etl.sync_source",
    autoretry_for=(Exception,),
    retry_backoff=10,
    retry_backoff_max=300,
    retry_jitter=True,
    retry_kwargs={"max_retries": 3},
)
def sync_source(source: str, full: bool = False) -> dict[str, int]:
    return run_sync(source, full=full)