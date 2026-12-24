from datetime import datetime
from aggregator.connectors import get_connector
from aggregator.db import connect
from aggregator.load import load_profiles


# Adds a 'running' row to sync_runs and returns its id
def start_run(conn, source: str) -> int:
    row = conn.execute(
        "INSERT INTO sync_runs (source) VALUES (%s) RETURNING id", (source,)
    ).fetchone()
    return row[0]


# Closes the sync_runs row with the final status, the counts and the error (if any)
def finish_run(conn, run_id: int, status: str, counts=None, error=None) -> None:
    counts = counts or {}
    conn.execute(
        """
        UPDATE sync_runs
            SET finished_at = clock_timestamp(), status = %s,
            inserted = %s, updated = %s, skipped = %s, error = %s
        WHERE id = %s
        """,
        (
            status,
            counts.get("inserted", 0),
            counts.get("updated", 0),
            counts.get("skipped", 0),
            error,
            run_id,
        ),
    )


# Returns the latest updated_at we already have for the source (None = first sync)
def get_since(conn, source: str) -> datetime | None:
    row = conn.execute(
        "SELECT max(updated_at) FROM profiles WHERE source = %s", (source,)
    ).fetchone()
    since = row[0]
    if since is not None:
        since = since.replace(tzinfo=None)
    return since


# Runs one sync of a source: fetch, load, and log the result in sync_runs
def run_sync(source: str, full: bool = False) -> dict[str, int]:
    connector = get_connector(source)
    with connect() as conn:
        run_id = start_run(conn, source)
        conn.commit()
        try:
            since = None if full else get_since(conn, source)
            counts = load_profiles(conn, source, connector.fetch(since))
            finish_run(conn, run_id, "success", counts)
            conn.commit()
        except Exception as exc:
            conn.rollback()
            finish_run(conn, run_id, "failed", error=str(exc))
            conn.commit()
            raise
    return counts