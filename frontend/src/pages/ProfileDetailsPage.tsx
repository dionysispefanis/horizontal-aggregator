import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getProfile } from "../api";
import { TYPE_LABELS } from "../types";
import type { ProfileDetail } from "../types";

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

// Page with the full details of one profile
export default function ProfileDetailsPage() {
  const { id } = useParams();
  const [profile, setProfile] = useState<ProfileDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Loads the profile whenever the id in the URL changes
  useEffect(() => {
    let cancelled = false;
    getProfile(Number(id))
      .then((result) => {
        if (!cancelled) {
          setProfile(result);
          setError(null);
        }
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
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

      <section className="placeholder">
        <h3>Similar profiles and potential partners</h3>
        <p>They will appear here once the ML results are ready.</p>
      </section>
    </main>
  );
}