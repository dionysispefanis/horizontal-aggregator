from collections.abc import Iterable
from psycopg.types.json import Jsonb
from aggregator.schemas import ProfileIn

BATCH_SIZE = 1000

# Inserts a new profile, or updates it if (source, source_id) already exists
UPSERT = """
INSERT INTO profiles (
    source, source_id, profile_type, name, description, industry, region,
    skills, services, needs, source_url, profile_url, updated_at,
    content_hash, attributes
)
VALUES (
    %(source)s, %(source_id)s, %(profile_type)s, %(name)s, %(description)s,
    %(industry)s, %(region)s, %(skills)s, %(services)s, %(needs)s,
    %(source_url)s, %(profile_url)s, %(updated_at)s, %(content_hash)s,
    %(attributes)s
)
ON CONFLICT (source, source_id) DO UPDATE SET
    profile_type = EXCLUDED.profile_type,
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    industry = EXCLUDED.industry,
    region = EXCLUDED.region,
    skills = EXCLUDED.skills,
    services = EXCLUDED.services,
    needs = EXCLUDED.needs,
    source_url = EXCLUDED.source_url,
    profile_url = EXCLUDED.profile_url,
    updated_at = EXCLUDED.updated_at,
    content_hash = EXCLUDED.content_hash,
    attributes = EXCLUDED.attributes,
    synced_at = now()
"""


# Writes a batch of profiles to the database
def write_batch(conn, profiles: list[ProfileIn]) -> None:
    rows = []
    for profile in profiles:
        row = profile.model_dump()
        row["attributes"] = Jsonb(row["attributes"])
        rows.append(row)
    with conn.cursor() as cur:
        cur.executemany(UPSERT, rows)


# Loads the profiles of one source: inserts the new, updates the changed, skips the same
# Returns how many profiles were inserted, updated and skipped
def load_profiles(conn, source: str, profiles: Iterable[ProfileIn]) -> dict[str, int]:
    rows = conn.execute(
        "SELECT source_id, content_hash FROM profiles WHERE source = %s", (source,)
    ).fetchall()
    existing = dict(rows)

    counts = {"inserted": 0, "updated": 0, "skipped": 0}
    batch = []
    for profile in profiles:
        if profile.source_id not in existing:
            counts["inserted"] += 1
        elif existing[profile.source_id] != profile.content_hash:
            counts["updated"] += 1
        else:
            counts["skipped"] += 1
            continue
        batch.append(profile)
        if len(batch) >= BATCH_SIZE:
            write_batch(conn, batch)
            batch = []
    if batch:
        write_batch(conn, batch)
    return counts