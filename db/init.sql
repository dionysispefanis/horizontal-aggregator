-- All profiles in one format

CREATE TABLE profiles (
    id              SERIAL PRIMARY KEY,
    source          TEXT NOT NULL,
    source_id       TEXT NOT NULL,
    profile_type    TEXT NOT NULL
                    CHECK (profile_type IN ('sme', 'young_entrepreneur', 'freelancer')),
    name            TEXT NOT NULL,
    description     TEXT,
    industry        TEXT,
    region          TEXT,
    skills          TEXT[] NOT NULL DEFAULT '{}',
    services        TEXT[] NOT NULL DEFAULT '{}',
    needs           TEXT[] NOT NULL DEFAULT '{}',
    source_url      TEXT,
    profile_url     TEXT,
    updated_at      TIMESTAMPTZ,
    synced_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    content_hash    TEXT,
    attributes      JSONB NOT NULL DEFAULT '{}',
    UNIQUE (source, source_id)
);


-- ML results: similar profiles 

CREATE TABLE similar_profiles (
    profile_id INTEGER NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    similar_id INTEGER NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    score      REAL NOT NULL,
    PRIMARY KEY (profile_id, similar_id)
);

-- ML results: one cluster per profile 

CREATE TABLE cluster_assignments (
    profile_id INTEGER PRIMARY KEY REFERENCES profiles(id) ON DELETE CASCADE,
    cluster_id INTEGER NOT NULL,
    label      TEXT
);


-- One row per synchronization run

CREATE TABLE sync_runs (
    id          SERIAL PRIMARY KEY,
    source      TEXT NOT NULL,
    started_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    status      TEXT NOT NULL DEFAULT 'running',
    inserted    INTEGER NOT NULL DEFAULT 0,
    updated     INTEGER NOT NULL DEFAULT 0,
    skipped     INTEGER NOT NULL DEFAULT 0,
    error       TEXT
);
