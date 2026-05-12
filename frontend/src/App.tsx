import { BrowserRouter, NavLink, Route, Routes } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import CheckDetail from "./pages/CheckDetail";

function Nav() {
  return (
    <nav style={{ background: "#1a1a2e", color: "#fff", padding: "12px 24px", display: "flex", alignItems: "center", gap: 24 }}>
      <span style={{ fontWeight: 700, fontSize: 16, letterSpacing: 1 }}>SRT</span>
      <NavLink to="/" style={({ isActive }) => ({ color: isActive ? "#4cc9f0" : "#aaa" })}>
        Проверки
      </NavLink>
    </nav>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Nav />
      <main style={{ padding: "24px" }}>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/checks/:id" element={<CheckDetail />} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}
