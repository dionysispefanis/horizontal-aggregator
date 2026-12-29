import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { getFilters, listProfiles } from "../api";
import { TYPE_LABELS } from "../types";
import type { Filters, ProfilePage } from "../types";

const PAGE_SIZE = 20;

// The search fields that are kept in the URL (?q=...&region=...)
const FIELDS = [
  "q",
  "profile_type",
  "source",
  "industry",
  "region",
  "skill",
  "sort",
] as const;
type Field = (typeof FIELDS)[number];
type FormValues = Record<Field, string>;

const EMPTY_FORM: FormValues = {
  q: "",
  profile_type: "",
  source: "",
  industry: "",
  region: "",
  skill: "",
  sort: "",
};

interface Option {
  value: string;
  label: string;
}

// Sort choices accepted by the API (empty = default order)
const SORT_CHOICES: Option[] = [
  { value: "", label: "Default" },
  { value: "name", label: "Name (A–Z)" },
  { value: "recent", label: "Recently updated" },
];

// Reads the search fields from the URL parameters
function readValues(params: URLSearchParams): FormValues {
  const values = { ...EMPTY_FORM };
  for (const field of FIELDS) {
    values[field] = params.get(field) ?? "";
  }
  return values;
}

// A labelled dropdown
function SelectField({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: string;
  options: Option[];
  onChange: (value: string) => void;
}) {
  return (
    <label className="field">
      {label}
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}

// Search page: search box, filters, results list and pagination.
// Everything the user chose lives in the URL (?q=...&page=2),
// so the Back button and shared links restore the same results.
export default function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const queryString = searchParams.toString();
  const applied = readValues(searchParams);
  const page = Math.max(1, Number(searchParams.get("page")) || 1);

  const [form, setForm] = useState<FormValues>(() => readValues(searchParams));
  const [filters, setFilters] = useState<Filters | null>(null);

  // The last result and the last error, each stored together with the URL
  // query it belongs to. Comparing that query with the current one tells us
  // if we are still waiting for an answer, without extra "loading" state.
  const [loaded, setLoaded] = useState<{ key: string; page: ProfilePage } | null>(
    null,
  );
  const [failed, setFailed] = useState<{ key: string; message: string } | null>(
    null,
  );

  const data = loaded?.page ?? null;
  const error = failed?.key === queryString ? failed.message : null;
  const loading = loaded?.key !== queryString && error === null;

  // Loads the values for the dropdowns once
  useEffect(() => {
    getFilters()
      .then(setFilters)
      .catch(() => setFilters(null));
  }, []);

  // Loads one page of results whenever anything in the URL changes
  useEffect(() => {
    let cancelled = false;
    const params = new URLSearchParams(queryString);
    const pageNumber = Math.max(1, Number(params.get("page")) || 1);
    listProfiles({
      ...readValues(params),
      page: pageNumber,
      page_size: PAGE_SIZE,
    })
      .then((result) => {
        if (!cancelled) setLoaded({ key: queryString, page: result });
      })
      .catch((err: Error) => {
        if (!cancelled) setFailed({ key: queryString, message: err.message });
      });
    return () => {
      cancelled = true;
    };
  }, [queryString]);

  // Changes one field of the form
  function setField(field: Field, value: string) {
    setForm((previous) => ({ ...previous, [field]: value }));
  }

  // Starts a new search from the first page, keeping only the non-empty fields
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const params: Record<string, string> = {};
    for (const field of FIELDS) {
      const value = form[field].trim();
      if (value) params[field] = value;
    }
    setSearchParams(params);
  }

  // Empties the form and shows all profiles again
  function handleClear() {
    setForm(EMPTY_FORM);
    setSearchParams({});
  }

  // Moves to another page of the same search
  function goToPage(newPage: number) {
    const params = new URLSearchParams(searchParams);
    params.set("page", String(newPage));
    setSearchParams(params);
    window.scrollTo(0, 0);
  }

  const typeOptions: Option[] = [
    { value: "", label: "All types" },
    ...(filters?.profile_types ?? []).map((type) => ({
      value: type,
      label: TYPE_LABELS[type] ?? type,
    })),
  ];
  const sourceOptions: Option[] = [
    { value: "", label: "All sources" },
    ...(filters?.sources ?? []).map((source) => ({
      value: source,
      label: source,
    })),
  ];
  const industryOptions: Option[] = [
    { value: "", label: "All industries" },
    ...(filters?.industries ?? []).map((industry) => ({
      value: industry,
      label: industry,
    })),
  ];

  const totalPages = data
    ? Math.max(1, Math.ceil(data.total / data.page_size))
    : 1;

  // Position of the first and last result on the current page (e.g. 21–40)
  const firstShown = data ? (data.page - 1) * data.page_size + 1 : 0;
  const lastShown = data ? firstShown + data.items.length - 1 : 0;

  return (
    <main className="container">
      <h1>Horizontal Aggregator</h1>
      <p className="subtitle">
        Find SMEs, young entrepreneurs and freelancers from several sources.
      </p>

      <form onSubmit={handleSubmit} className="search-form">
        <div className="search-row">
          <input
            type="search"
            value={form.q}
            onChange={(event) => setField("q", event.target.value)}
            placeholder="Search by name, keyword, service or skill"
            aria-label="Search profiles"
            minLength={2}
          />
          <button type="submit">Search</button>
        </div>

        <div className="filters">
          <SelectField
            label="Profile type"
            value={form.profile_type}
            options={typeOptions}
            onChange={(value) => setField("profile_type", value)}
          />
          <SelectField
            label="Source"
            value={form.source}
            options={sourceOptions}
            onChange={(value) => setField("source", value)}
          />
          <SelectField
            label="Industry"
            value={form.industry}
            options={industryOptions}
            onChange={(value) => setField("industry", value)}
          />
          <label className="field">
            Region
            <input
              type="text"
              value={form.region}
              onChange={(event) => setField("region", event.target.value)}
              placeholder="e.g. Berlin"
            />
          </label>
          <label className="field">
            Skill
            <input
              type="text"
              value={form.skill}
              onChange={(event) => setField("skill", event.target.value)}
              placeholder="e.g. Python"
            />
          </label>
          <SelectField
            label="Sort by"
            value={form.sort}
            options={SORT_CHOICES}
            onChange={(value) => setField("sort", value)}
          />
        </div>

        <button type="button" className="secondary" onClick={handleClear}>
          Clear filters
        </button>
      </form>

      {error && <p className="error">Could not load profiles: {error}</p>}
      {!data && !error && <p>Loading…</p>}

      {data && (
        <>
          <p className="total">
            {data.total.toLocaleString()} profiles found
            {applied.q ? ` for “${applied.q}”` : ""}
            {data.total > 0 && (
              <span className="muted">
                {" "}
                · showing {firstShown.toLocaleString()}–
                {lastShown.toLocaleString()}
              </span>
            )}
          </p>

          {data.total === 0 && (
            <p className="empty">
              No profiles match your search. Try a different keyword or remove
              some filters.
            </p>
          )}

          <ul
            className={loading ? "results is-loading" : "results"}
            aria-busy={loading}
          >
            {data.items.map((profile) => (
              <li key={profile.id} className="card">
                <div className="card-header">
                  <h2>{profile.name}</h2>
                  <div className="badges">
                    {profile.anonymous && (
                      <span
                        className="badge badge-anon"
                        title="The original text is not shown to protect privacy"
                      >
                        Anonymous
                      </span>
                    )}
                    <span className={`badge badge-${profile.profile_type}`}>
                      {TYPE_LABELS[profile.profile_type] ?? profile.profile_type}
                    </span>
                  </div>
                </div>
                <p className="meta">
                  <span className="source-tag">{profile.source}</span>
                  {profile.region ? ` · ${profile.region}` : ""}
                  {profile.industry ? ` · ${profile.industry}` : ""}
                </p>
                {profile.snippet && <p className="snippet">{profile.snippet}…</p>}
                {profile.skills.length > 0 && (
                  <ul className="tags">
                    {profile.skills.slice(0, 8).map((skill, index) => (
                      <li key={`${skill}-${index}`}>{skill}</li>
                    ))}
                  </ul>
                )}
                <Link to={`/profiles/${profile.id}`} className="button">
                  View details
                </Link>
              </li>
            ))}
          </ul>

          {data.total > 0 && (
            <div className="pagination">
              <button
                disabled={page <= 1 || loading}
                onClick={() => goToPage(page - 1)}
              >
                ← Previous
              </button>
              <span>
                Page {page} of {totalPages.toLocaleString()}
              </span>
              <button
                disabled={page >= totalPages || loading}
                onClick={() => goToPage(page + 1)}
              >
                Next →
              </button>
            </div>
          )}
        </>
      )}
    </main>
  );
}