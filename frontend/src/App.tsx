import { Route, Routes } from "react-router-dom";
import ProfileDetailsPage from "./pages/ProfileDetailsPage";
import SearchPage from "./pages/SearchPage";

// Maps each URL to its page
export default function App() {
  return (
    <Routes>
      <Route path="/" element={<SearchPage />} />
      <Route path="/profiles/:id" element={<ProfileDetailsPage />} />
    </Routes>
  );
}