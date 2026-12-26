# Data sources

Profiles are loaded from existing public datasets and APIs. Raw files go into
`data/` (git-ignored). Total in the database: **80,936 profiles**.

| Source | Profile type | Format | Profiles | Licence |
|---|---|---|---|---|
| CORDIS (FP7, H2020, Horizon Europe) | `sme` | CSV in zip | 23,075 | CC BY 4.0 (attribution required) |
| Y Combinator (yc-oss) | `young_entrepreneur` | JSON | 4,184 | not stated |
| Resume Atlas (Hugging Face) | `freelancer` | CSV | 12,078 | MIT |
| Hacker News hiring threads | `sme` 21,725, `freelancer` 19,874 | Algolia API | 41,599 | not stated |

Profiles with fewer than 30 words of text do not go to the ML step. Field
mappings are in `aggregator/connectors/<source>.py`.

## CORDIS

Download: "Download projects as open data" on cordis.europa.eu/projects, one zip
per programme. `organization.csv` and `project.csv` are joined on
`organization.projectID = project.id`. Separator `;`.

- Filter: SME in at least one participation **and** `activityType = PRC`
  (private company): 23,075 organisations.
- Description: the `objective` of the organisation's projects, limited to 2,000
  characters. Industry and skills come from `euroSciVoc.csv`.
- FP7 only enriches organisations found in the other programmes (it has no SME
  flag and no keywords).
- About 1.5% of the `project.csv` rows are malformed and skipped.

## Y Combinator

Download: `yc-oss.github.io/api/companies/all.json` (static JSON, unofficial).

- Filter: status Active or Public, with a name and a `long_description`:
  4,184 companies.
- The source has no update date, so only the content hash decides whether a
  profile changed.

## Resume Atlas

Dataset `ahmedheakl/resume-atlas` on Hugging Face, file `train.csv`.

- 13,389 rows (`Category`, `Text`) become 12,078 profiles after cleaning and
  removing identical texts.
- Phone numbers, links and email-like words are removed. Name is
  `<Category> #<row number>`, industry is the category. No region or skills.

## Hacker News

Source: Algolia API (`hn.algolia.com/api/v1`, no key) for the threads of the
account `whoishiring`. The Parquet history dataset is not used: one code path
serves both history and new posts, ids are the same, and there is no dataset
licence to worry about.

- "Who is hiring" posts become `sme` profiles. `source_id` is
  `company:<slug>`, the name is the first segment before `|`, `needs` is the
  second segment.
- "Who wants to be hired" posts become `freelancer` profiles. `source_id` is
  `person:<sha256(username)[:16]>`, the name is `Freelancer #xxxxxx`, region
  comes from the `Location:` line and skills from the `Technologies:` line.
- The third thread ("Freelancer? Seeking freelancer?") is skipped.
- Only top-level comments. One profile per company or person (the latest post).
- Partial sync reads the threads of the 35 days before the last sync and only
  comments newer than it.

## Sync

Every source goes through the same load step: `INSERT ... ON CONFLICT (source,
source_id) DO UPDATE`, and a `content_hash` decides whether a profile is
rewritten. The first sync of a source is full; later ones are partial (`since`),
unless `full` is requested. Every run is logged in `sync_runs`.

Syncs run as Celery jobs on the `etl` queue: started by hand
(`python -m aggregator.enqueue <source> [full]`) or by Celery Beat (a partial
sync of every source daily at 03:00 UTC).

Measured: Hacker News first import about 10 minutes, full re-sync about 11.5
minutes, partial sync 2 to 5 seconds. A partial sync of the other sources takes
a few seconds.

## Privacy

Only public data. No usernames and no contact details (phone numbers, emails,
links) are stored: they are removed with regular expressions. Anonymous profiles
get a generated `name` and `attributes.anonymous = true`.

Known limits: the free text of Resume Atlas and Hacker News posts can still
contain a person's name; the Hacker News `source_id` is a hash of the username,
which is pseudonymisation and not anonymisation. The UI does not show the raw
text of anonymous profiles.

