from api.db import connect


# Returns one profile as a dict, or None if the id does not exist
# The description is NULL for anonymous profiles, so the raw text never leaves the database
def get_profile(profile_id: int) -> dict | None:
    query = """
        SELECT p.id, p.source, p.profile_type, p.name, p.industry, p.region,
               p.skills, p.services, p.needs,
               CASE WHEN COALESCE((p.attributes->>'anonymous')::boolean, false)
                    THEN NULL ELSE p.description END AS description,
               p.source_url, p.profile_url, p.updated_at, p.synced_at,
               COALESCE((p.attributes->>'anonymous')::boolean, false) AS anonymous,
               c.cluster_id, c.label AS cluster_label
        FROM profiles p
        LEFT JOIN cluster_assignments c ON c.profile_id = p.id
        WHERE p.id = %s
    """
    with connect() as conn:
        return conn.execute(query, (profile_id,)).fetchone()