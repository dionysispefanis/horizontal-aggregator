import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getProfile, getSimilar } from "../api";
import { TYPE_LABELS } from "../types";
import type { ProfileDetail, SimilarProfile } from "../types";

// Shows a titled list of tags (skills, services, needs); nothing if the list is empty
function TagList({ title, items }: { title: string; items: string[] }) {
  if (items.length === 0) return null;
  return (
    <section>
      <h3>{title}</h3>
      <ul className="tags">
        {items.map((item, index) => (
          <li key={`${item}-${index}`}>{item}</li>
        ))}
      </ul>
    </section>
  );
}

// Loads and shows one profile with its similar profiles.
// The page below gives it a new key for every id, so opening another
// profile starts from a clean state.
function ProfileDetails({ id }: { id: number }) {
  const [profile, setProfile] = useState<ProfileDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [similar, setSimilar] = useState<SimilarProfile[] | null>(null);
  const [similarError, setSimilarError] = useState<string | null>(null);

  // Loads the profile
  useEffect(() => {
    let cancelled = false;
    getProfile(id)
      .then((result) => {
        if (!cancelled) setProfile(result);
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      });
    return () => {
      cancelled = true;
    };
  }, [id]);

  // Loads the similar profiles (empty until the ML job has run)
  useEffect(() => {
    let cancelled = false;
    getSimilar(id)
      .then((result) => {
        if (!cancelled) setSimilar(result);
      })
      .catch((err: Error) => {
        if (!cancelled) setSimilarError(err.message);
      });
    return () => {
      cancelled = true;
    };
  }, [id]);

  if (error) {
    return (
      <main className="container">
        <Link to="/">← Back to search</Link>
        <p className="error">{error}</p>
      </main>
    );
  }

  if (!profile) {
    return (
      <main className="container">
        <p>Loading…</p>
      </main>
    );
  }

  const originalUrl = profile.profile_url ?? profile.source_url;

  return (
    <main className="container">
      <Link to="/">← Back to search</Link>

      <div className="card-header">
        <h1>{profile.name}</h1>
        <span className={`badge badge-${profile.profile_type}`}>
          {TYPE_LABELS[profile.profile_type] ?? profile.profile_type}
        </span>
      </div>

      <dl className="facts">
        <dt>Source</dt>
        <dd>{profile.source}</dd>
        {profile.region && (
          <>
            <dt>Region</dt>
            <dd>{profile.region}</dd>
          </>
        )}
        {profile.industry && (
          <>
            <dt>Industry</dt>
            <dd>{profile.industry}</dd>
          </>
        )}
        {profile.updated_at && (
          <>
            <dt>Last updated</dt>
            <dd>{new Date(profile.updated_at).toLocaleDateString()}</dd>
          </>
        )}
        {profile.cluster_label && (
          <>
            <dt>Cluster</dt>
            <dd>{profile.cluster_label}</dd>
          </>
        )}
      </dl>

      {profile.anonymous ? (
        <p className="note">
          Anonymous profile: the original text is not shown to protect privacy.
        </p>
      ) : (
        profile.description && (
          <section>
            <h3>Description</h3>
            <p className="description">{profile.description}</p>
          </section>
        )
      )}

      <TagList title="Skills" items={profile.skills} />
      <TagList title="Services" items={profile.services} />
      <TagList title="Needs" items={profile.needs} />

      {originalUrl && (
        <p>
          <a href={originalUrl} target="_blank" rel="noreferrer">
            Open the original profile ↗
          </a>
        </p>
      )}

      <section>
        <h3>Similar profiles</h3>
        {similarError && <p className="error">{similarError}</p>}
        {!similar && !similarError && <p>Loading…</p>}
        {similar && similar.length === 0 && (
          <p className="muted">
            No similar profiles yet. They appear after the ML job has run.
          </p>
        )}
        {similar && similar.length > 0 && (
          <ul className="similar">
            {similar.map((item) => (
              <li key={item.id} className="card">
                <div className="card-header">
                  <h4>
                    <Link to={`/profiles/${item.id}`}>{item.name}</Link>
                  </h4>
                  <span className="score">{Math.round(item.score * 100)}% similar</span>
                </div>
                <p className="meta">
                  {TYPE_LABELS[item.profile_type] ?? item.profile_type} · {item.source}
                  {item.region ? ` · ${item.region}` : ""}
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="placeholder">
        <h3>Potential partners</h3>
        <p>Suggested partners will appear here once matchmaking is available.</p>
      </section>
    </main>
  );
}

// Page with the full details of one profile
export default function ProfileDetailsPage() {
  const { id } = useParams();
  return <ProfileDetails key={id} id={Number(id)} />;
}