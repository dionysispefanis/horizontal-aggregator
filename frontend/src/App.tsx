import { Link, Route, Routes } from "react-router-dom";
import AnalyticsPage from "./pages/AnalyticsPage";
import ProfileDetailsPage from "./pages/ProfileDetailsPage";
import SearchPage from "./pages/SearchPage";

// Top menu and the mapping of each URL to its page
export default function App() {
  return (
    <>
      <nav className="topnav">
        <Link to="/">Search</Link>
        <Link to="/analytics">Analytics</Link>
      </nav>
      <Routes>
        <Route path="/" element={<SearchPage />} />
        <Route path="/profiles/:id" element={<ProfileDetailsPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
      </Routes>
    </>
  );
}