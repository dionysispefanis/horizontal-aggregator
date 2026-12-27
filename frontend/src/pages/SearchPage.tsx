import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { listProfiles } from "../api";
import { TYPE_LABELS } from "../types";
import type { ProfilePage } from "../types";

const PAGE_SIZE = 20;

// Search page: search box, results list and pagination.
// The search text and the page number live in the URL (?q=...&page=2),
// so the Back button and shared links restore the same results.
export default function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const q = searchParams.get("q") ?? "";
  const page = Math.max(1, Number(searchParams.get("page")) || 1);

  const [text, setText] = useState(q);
  const [data, setData] = useState<ProfilePage | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Loads one page of results whenever the search text or the page changes
  useEffect(() => {
    let cancelled = false;
    listProfiles({ q, page, page_size: PAGE_SIZE })
      .then((result) => {
        if (!cancelled) {
          setData(result);
          setError(null);
        }
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      });
    return () => {
      cancelled = true;
    };
  }, [q, page]);

  // Starts a new search from the first page
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = text.trim();
    setSearchParams(trimmed ? { q: trimmed } : {});
  }

  // Moves to another page of the same search
  function goToPage(newPage: number) {
    const params: Record<string, string> = { page: String(newPage) };
    if (q) params.q = q;
    setSearchParams(params);
    window.scrollTo(0, 0);
  }

  const totalPages = data
    ? Math.max(1, Math.ceil(data.total / data.page_size))
    : 1;

  return (
    <main className="container">
      <h1>Horizontal Aggregator</h1>
      <p className="subtitle">
        Find SMEs, young entrepreneurs and freelancers from several sources.
      </p>

      <form onSubmit={handleSubmit} className="search-form">
        <input
          type="search"
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="Search by name, keyword, service or skill"
          minLength={2}
        />
        <button type="submit">Search</button>
      </form>

      {error && <p className="error">Could not load profiles: {error}</p>}
      {!data && !error && <p>Loading…</p>}

      {data && (
        <>
          <p className="total">
            {data.total.toLocaleString()} profiles found
            {q ? ` for “${q}”` : ""}
          </p>

          <ul className="results">
            {data.items.map((profile) => (
              <li key={profile.id} className="card">
                <div className="card-header">
                  <h2>{profile.name}</h2>
                  <span className={`badge badge-${profile.profile_type}`}>
                    {TYPE_LABELS[profile.profile_type] ?? profile.profile_type}
                  </span>
                </div>
                <p className="meta">
                  Source: {profile.source}
                  {profile.region ? ` · ${profile.region}` : ""}
                  {profile.industry ? ` · ${profile.industry}` : ""}
                </p>
                {profile.snippet && <p className="snippet">{profile.snippet}…</p>}
                {profile.anonymous && (
                  <p className="note">
                    Anonymous profile: the original text is not shown.
                  </p>
                )}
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

          <div className="pagination">
            <button disabled={page <= 1} onClick={() => goToPage(page - 1)}>
              ← Previous
            </button>
            <span>
              Page {page} of {totalPages.toLocaleString()}
            </span>
            <button
              disabled={page >= totalPages}
              onClick={() => goToPage(page + 1)}
            >
              Next →
            </button>
          </div>
        </>
      )}
    </main>
  );
}