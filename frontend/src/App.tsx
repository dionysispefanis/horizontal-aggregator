import { Link, NavLink, Route, Routes } from "react-router-dom";
import AnalyticsPage from "./pages/AnalyticsPage";
import ProfileDetailsPage from "./pages/ProfileDetailsPage";
import SearchPage from "./pages/SearchPage";

// Shown for any address that matches no page
function NotFoundPage() {
  return (
    <main className="container">
      <h1>Page not found</h1>
      <p>This address does not exist.</p>
      <Link to="/">← Back to search</Link>
    </main>
  );
}

// Top menu (the current page is highlighted) and the mapping of each URL to its page
export default function App() {
  return (
    <>
      <nav className="topnav">
        <NavLink to="/" end>
          Search
        </NavLink>
        <NavLink to="/analytics">Analytics</NavLink>
      </nav>
      <Routes>
        <Route path="/" element={<SearchPage />} />
        <Route path="/profiles/:id" element={<ProfileDetailsPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </>
  );
}