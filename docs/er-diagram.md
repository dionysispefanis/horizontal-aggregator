# Database schema

```mermaid
erDiagram
    profiles ||--o{ similar_profiles : "profile_id"
    profiles ||--o{ similar_profiles : "similar_id"
    profiles ||--o| cluster_assignments : "profile_id"

    profiles {
        int id PK
        text source UK
        text source_id UK
        text profile_type
        text name
        text description
        text industry
        text region
        text[] skills
        text[] services
        text[] needs
        text source_url
        text profile_url
        timestamptz updated_at
        timestamptz synced_at
        text content_hash
        jsonb attributes
    }
    similar_profiles {
        int profile_id PK, FK
        int similar_id PK, FK
        real score
    }
    cluster_assignments {
        int profile_id PK, FK
        int cluster_id
        text label
    }
    sync_runs {
        int id PK
        text source
        timestamptz started_at
        timestamptz finished_at
        text status
        int inserted
        int updated
        int skipped
        text error
    }
```