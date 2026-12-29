import { useEffect, useState } from "react";
import { getStats } from "../api";
import { TYPE_LABELS } from "../types";
import type { CountItem, Stats } from "../types";

// A titled list of horizontal bars, one per label.
// The longest bar is the biggest number; the others are scaled to it.
function BarList({
  title,
  items,
  format,
}: {
  title: string;
  items: CountItem[];
  format?: (label: string) => string;
}) {
  const max = Math.max(1, ...items.map((item) => item.count));
  return (
    <section className="chart">
      <h3>{title}</h3>
      {items.map((item) => (
        <div key={item.label} className="bar-row">
          <span className="bar-label" title={item.label}>
            {format ? format(item.label) : item.label}
          </span>
          <div className="bar-track">
            <div
              className="bar-fill"
              style={{ width: `${(item.count / max) * 100}%` }}
            />
          </div>
          <span className="bar-count">{item.count.toLocaleString()}</span>
        </div>
      ))}
    </section>
  );
}

// Analytics page: how many profiles there are per source, type, industry and region
export default function AnalyticsPage() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Loads the numbers once
  useEffect(() => {
    let cancelled = false;
    getStats()
      .then((result) => {
        if (!cancelled) setStats(result);
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <main className="container">
      <h1>Analytics</h1>
      {error && <p className="error">Could not load the numbers: {error}</p>}
      {!stats && !error && <p>Loading…</p>}
      {stats && (
        <>
          <p className="total">{stats.total.toLocaleString()} profiles in total</p>
          <BarList title="By source" items={stats.by_source} />
          <BarList
            title="By profile type"
            items={stats.by_type}
            format={(label) => TYPE_LABELS[label] ?? label}
          />
          <BarList title="Top 10 industries" items={stats.by_industry} />
          <BarList title="Top 10 regions (as written in the sources)" items={stats.by_region} />
        </>
      )}
    </main>
  );
}