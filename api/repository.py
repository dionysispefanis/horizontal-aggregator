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


# Builds the WHERE part of a query from the filters that were given
# Only fixed SQL text is added here, the values travel separately as parameters
def build_where(
    profile_type: str | None,
    source: str | None,
    industry: str | None,
    region: str | None,
    skill: str | None,
) -> tuple[str, list]:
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
        params.append(f"%{region}%")
    if skill:
        conditions.append(
            "EXISTS (SELECT 1 FROM unnest(skills) AS s(skill) WHERE lower(s.skill) = lower(%s))"
        )
        params.append(skill)
    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    return where, params


# Returns one page of profile cards that match the filters, and how many profiles match in total
# The snippet is the first 200 characters of the description, NULL for anonymous profiles
def list_profiles(
    page: int,
    page_size: int,
    profile_type: str | None = None,
    source: str | None = None,
    industry: str | None = None,
    region: str | None = None,
    skill: str | None = None,
) -> tuple[list[dict], int]:
    where, params = build_where(profile_type, source, industry, region, skill)
    query = f"""
        SELECT id, source, profile_type, name, industry, region, skills,
               CASE WHEN COALESCE((attributes->>'anonymous')::boolean, false)
                    THEN NULL ELSE left(description, 200) END AS snippet,
               COALESCE((attributes->>'anonymous')::boolean, false) AS anonymous
        FROM profiles
        {where}
        ORDER BY id
        LIMIT %s OFFSET %s
    """
    count_query = f"SELECT count(*) AS n FROM profiles {where}"
    with connect() as conn:
        items = conn.execute(query, params + [page_size, (page - 1) * page_size]).fetchall()
        total = conn.execute(count_query, params).fetchone()["n"]
    return items, total