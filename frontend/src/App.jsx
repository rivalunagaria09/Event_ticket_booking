import { Navigate, NavLink, Route, Routes, useNavigate } from "react-router-dom";
import { useAuth } from "./AuthContext.jsx";
import Admin from "./pages/Admin.jsx";
import Events from "./pages/Events.jsx";
import Login from "./pages/Login.jsx";
import MyBookings from "./pages/MyBookings.jsx";
import Register from "./pages/Register.jsx";

function Protected({ children, adminOnly = false }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (adminOnly && user.role !== "admin") return <Navigate to="/" replace />;
  return children;
}

function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const link = ({ isActive }) =>
    `rounded-md px-3 py-1.5 text-sm font-medium ${isActive ? "bg-white/20 text-white" : "text-indigo-100 hover:bg-white/10"}`;
  return (
    <header className="bg-gradient-to-r from-indigo-700 to-violet-600 shadow">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center gap-2 px-4 py-3">
        <NavLink to="/" className="mr-4 text-lg font-extrabold tracking-tight text-white">🎟️ TicketNest</NavLink>
        {user && <NavLink to="/" end className={link}>Events</NavLink>}
        {user && <NavLink to="/bookings" className={link}>My Bookings</NavLink>}
        {user?.role === "admin" && <NavLink to="/admin" className={link}>Admin</NavLink>}
        <div className="ml-auto flex items-center gap-3">
          {user ? (
            <>
              <span className="hidden text-sm text-indigo-100 sm:inline">Hi, {user.full_name}{user.role === "admin" && " (admin)"}</span>
              <button className="btn btn-ghost !py-1" onClick={() => { logout(); navigate("/login"); }}>Log out</button>
            </>
          ) : (
            <>
              <NavLink to="/login" className={link}>Log in</NavLink>
              <NavLink to="/register" className={link}>Register</NavLink>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}

export default function App() {
  return (
    <>
      <Navbar />
      <main className="mx-auto max-w-6xl px-4 py-6">
        <Routes>
          <Route path="/" element={<Protected><Events /></Protected>} />
          <Route path="/bookings" element={<Protected><MyBookings /></Protected>} />
          <Route path="/admin" element={<Protected adminOnly><Admin /></Protected>} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </>
  );
}
