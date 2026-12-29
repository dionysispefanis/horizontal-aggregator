from api.db import connect

# Whitelist of sort options: the API value -> the ORDER BY text.
# The user never writes SQL, they only pick a key from this dict.
# "id" is always the last criterion so pages are stable.
SORT_OPTIONS = {
    "id": "id",
    "name": "lower(name), id",
    "recent": "updated_at DESC NULLS LAST, id",
}


# Turns user text into a safe ILIKE pattern: the characters % _ and \
# are escaped so they match themselves instead of acting as wildcards
def like_pattern(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


# Returns one profile by id, or None if it does not exist.
# Anonymous profiles never expose the raw description.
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


# Returns the profiles most similar to the given one (from the ML table
# similar_profiles), best first. Anonymous profiles get no snippet.
def get_similar(profile_id: int, limit: int = 10) -> list[dict]:
    query = """
        SELECT p.id, p.source, p.profile_type, p.name, p.industry, p.region,
               p.skills,
               CASE WHEN COALESCE((p.attributes->>'anonymous')::boolean, false)
                    THEN NULL ELSE left(p.description, 200) END AS snippet,
               COALESCE((p.attributes->>'anonymous')::boolean, false) AS anonymous,
               s.score
        FROM similar_profiles s
        JOIN profiles p ON p.id = s.similar_id
        WHERE s.profile_id = %s
        ORDER BY s.score DESC, p.id
        LIMIT %s
    """
    with connect() as conn:
        return conn.execute(query, (profile_id, limit)).fetchall()


# Builds the WHERE clause and its parameters from the optional filters.
# Only fixed SQL fragments go into the text; user values go into params (%s).
def build_where(profile_type, source, industry, region, skill, q) -> tuple[str, list]:
    conditions = []
    params = []

    if profile_type:
        conditions.append("profile_type = %s")
        params.append(profile_type)
    if source:
        conditions.append("source = %s")
        params.append(source)
    if industry:
        conditions.append("industry = %s")
        params.append(industry)
    if region:
        conditions.append("region ILIKE %s")
        params.append(like_pattern(region))
    if skill:
        conditions.append(
            "EXISTS (SELECT 1 FROM unnest(skills) AS s(skill) "
            "WHERE lower(s.skill) = lower(%s))"
        )
        params.append(skill)
    if q:
        # Free-text search over name, description, skills and services
        conditions.append(
            "(name ILIKE %s OR description ILIKE %s "
            "OR array_to_string(skills, ' ') ILIKE %s "
            "OR array_to_string(services, ' ') ILIKE %s)"
        )
        params.extend([like_pattern(q)] * 4)

    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    return where, params


# Returns one page of profile summaries and the total number of matches.
# Anonymous profiles get no snippet.
def list_profiles(
    page,
    page_size,
    profile_type=None,
    source=None,
    industry=None,
    region=None,
    skill=None,
    q=None,
    sort="id",
):
    where, params = build_where(profile_type, source, industry, region, skill, q)
    order_by = SORT_OPTIONS[sort]

    query = f"""
        SELECT id, source, profile_type, name, industry, region, skills,
               CASE WHEN COALESCE((attributes->>'anonymous')::boolean, false)
                    THEN NULL ELSE left(description, 200) END AS snippet,
               COALESCE((attributes->>'anonymous')::boolean, false) AS anonymous
        FROM profiles
        {where}
        ORDER BY {order_by}
        LIMIT %s OFFSET %s
    """
    count_query = f"SELECT count(*) AS n FROM profiles {where}"

    with connect() as conn:
        items = conn.execute(query, params + [page_size, (page - 1) * page_size]).fetchall()
        total = conn.execute(count_query, params).fetchone()["n"]
    return items, total


# Returns the distinct values the UI needs for its filter dropdowns
def get_filters() -> dict:
    with connect() as conn:
        types = conn.execute(
            "SELECT DISTINCT profile_type FROM profiles ORDER BY 1"
        ).fetchall()
        sources = conn.execute(
            "SELECT DISTINCT source FROM profiles ORDER BY 1"
        ).fetchall()
        industries = conn.execute(
            "SELECT DISTINCT industry FROM profiles "
            "WHERE industry IS NOT NULL AND industry <> '' ORDER BY 1"
        ).fetchall()
    return {
        "profile_types": [r["profile_type"] for r in types],
        "sources": [r["source"] for r in sources],
        "industries": [r["industry"] for r in industries],
    }


# Runs a "label + number of profiles" query and returns it as a list of
# {"label": ..., "count": ...}. The query must give the columns label and n.
def count_by(conn, query: str) -> list[dict]:
    return [{"label": r["label"], "count": r["n"]} for r in conn.execute(query).fetchall()]


# Returns the numbers for the Analytics page: the total and the number of
# profiles per source, type, industry (top 10) and region (top 10).
# Regions are free text in the sources, so the same place can appear
# written in several ways.
def get_stats() -> dict:
    with connect() as conn:
        total = conn.execute("SELECT count(*) AS n FROM profiles").fetchone()["n"]
        by_source = count_by(
            conn,
            "SELECT source AS label, count(*) AS n FROM profiles "
            "GROUP BY source ORDER BY n DESC, label",
        )
        by_type = count_by(
            conn,
            "SELECT profile_type AS label, count(*) AS n FROM profiles "
            "GROUP BY profile_type ORDER BY n DESC, label",
        )
        by_industry = count_by(
            conn,
            "SELECT industry AS label, count(*) AS n FROM profiles "
            "WHERE industry IS NOT NULL AND industry <> '' "
            "GROUP BY industry ORDER BY n DESC, label LIMIT 10",
        )
        by_region = count_by(
            conn,
            "SELECT region AS label, count(*) AS n FROM profiles "
            "WHERE region IS NOT NULL AND region <> '' "
            "GROUP BY region ORDER BY n DESC, label LIMIT 10",
        )
    return {
        "total": total,
        "by_source": by_source,
        "by_type": by_type,
        "by_industry": by_industry,
        "by_region": by_region,
    }