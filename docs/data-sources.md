# Data sources

Profiles are loaded from existing public datasets and APIs. Raw files go into `data/` (git-ignored).

| Source | Profile type | Format | Size | Licence |
|---|---|---|---|---|
| CORDIS (FP7, H2020, Horizon Europe) | `sme` | CSV in zip | 56,099 companies | CC BY 4.0 (attribution required) |
| Y Combinator (yc-oss) | `young_entrepreneur` | JSON | ~4,000 | not stated |
| Synthetic LinkedIn profiles (Hugging Face) | `freelancer` | Parquet / rows API | 6,904 | not stated |
| Resume Atlas (Hugging Face) | `freelancer` | CSV | 13,389 | MIT |
| Hacker News hiring threads | company with needs, `freelancer` | Parquet (history), Algolia API (new posts) | 111,502 raw posts | not stated |

Profiles with fewer than 30 words of text do not go to the ML step. A content
hash decides whether a profile changed.

## CORDIS

Download: "Download projects as open data" on cordis.europa.eu/projects, one zip
per programme. Two files: `organization.csv` (one row per organisation per
project) and `project.csv` (one row per project), joined on
`organization.projectID = project.id`. Separator `;`, encoding UTF-8.

- Fields: `organisationID`, `name`, description from the `objective` of the
  organisation's projects, skills from `keywords`, region from `city` and
  `country`, `organizationURL`, latest `contentUpdateDate`.
- Filter: `activityType = PRC` (private company) or `SME = true`.
- Cleaning: read ids as text, merge the three programmes by `organisationID`,
  limit the description length. Drop street, postcode, geolocation, contact form,
  VAT number.

## Y Combinator

Download: `yc-oss.github.io/api/companies/all.json` (static JSON).

- Fields: `id`, `name`, `long_description`, `industry`, `tags`,
  `all_locations`, `url`.
- Filter: status Active or Public, with a description.
- Cleaning: no update date, so the ingest date is used.

## Synthetic LinkedIn profiles

Dataset `ilsilfverskiold/linkedin_profiles_synthetic` on Hugging Face.

- Fields: row index, `FirstName` and `LastName`, `About Me`, `Skills`,
  `Location`.
- Cleaning: request only these columns (never the embedding columns), split
  `Skills` on `;`, normalise locations (the same city appears with several
  spellings).

## Resume Atlas

Dataset `ahmedheakl/resume-atlas` on Hugging Face, file `train.csv`.

- Fields: row index, generated name (e.g. `Accountant #1234`), `Text` as
  description, `Category` as industry. No region or link.

## Hacker News

History: dataset `dansbecker/hackernews_hiring_posts` on Hugging Face. New
posts: Algolia API (`hn.algolia.com/api/v1`, no key), filtered by `created_at_i`.
Threads: "Who is hiring", "Who wants to be hired", "Freelancer? Seeking
freelancer?".

- Fields: Algolia `objectID`, company name (hiring posts) or generated label,
  cleaned text, `Location` and `Technologies` lines when present, link to the
  monthly thread. Hiring posts also fill `needs`.
- Cleaning: keep only top-level comments, remove HTML, links and emails, keep one
  profile per person and per company (latest post).

## Privacy

Companies, anonymous profiles, and profiles labelled synthetic by the dataset
author. No names, usernames or contact details of real individuals are stored.
Anonymous profiles get a generated `name` and an anonymous flag; the UI shows
"—" for missing fields.

